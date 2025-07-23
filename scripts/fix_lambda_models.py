#!/usr/bin/env python3
"""
Fix Lambda function model access and update to working models
"""

import boto3
import json
import zipfile
import os
import tempfile

# Configuration
ENVIRONMENT = 'dev'
REGION = 'us-east-1'

# Initialize AWS clients
lambda_client = boto3.client('lambda', region_name=REGION)
bedrock = boto3.client('bedrock', region_name=REGION)

def test_model_access():
    """Test which models are actually accessible"""
    
    bedrock_runtime = boto3.client('bedrock-runtime', region_name=REGION)
    
    models_to_test = [
        'amazon.nova-lite-v1:0',
        'amazon.nova-pro-v1:0',
        'amazon.titan-text-express-v1',
        'anthropic.claude-3-haiku-20240307-v1:0'
    ]
    
    working_models = []
    
    for model_id in models_to_test:
        try:
            # Test with a simple prompt
            response = bedrock_runtime.invoke_model(
                modelId=model_id,
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": "Hello"}]}],
                    "max_tokens": 10,
                    "temperature": 0.1
                })
            )
            working_models.append(model_id)
            print(f"✅ {model_id} - WORKING")
        except Exception as e:
            print(f"❌ {model_id} - ERROR: {str(e)}")
    
    return working_models

def update_lambda_function():
    """Update Lambda function with working model"""
    
    function_name = f'ProcessRFPDocument-{ENVIRONMENT}'
    
    # Updated Lambda function code
    updated_code = '''import json
import boto3
import uuid
import os
from datetime import datetime
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
bedrock = boto3.client('bedrock-runtime')
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event, context):
    """
    Process uploaded RFP/RFI documents using Amazon Nova or fallback models
    """
    
    try:
        # Extract document information from S3 event
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        logger.info(f"Processing document: s3://{bucket}/{key}")
        
        # Get document content from S3
        response = s3.get_object(Bucket=bucket, Key=key)
        document_content = response['Body'].read()
        
        # Generate document ID from key if not in metadata
        document_id = key.split('/')[-1].split('.')[0]
        if document_id.startswith('doc-'):
            pass  # Already has proper format
        else:
            document_id = f"doc-{int(datetime.now().timestamp())}-{str(uuid.uuid4())[:8]}"
        
        # Try multiple models in order of preference
        models_to_try = [
            'amazon.nova-lite-v1:0',
            'amazon.titan-text-express-v1',
            'anthropic.claude-3-haiku-20240307-v1:0'
        ]
        
        analysis_result = None
        model_used = None
        
        for model_id in models_to_try:
            try:
                logger.info(f"Trying model: {model_id}")
                
                # Prepare prompt based on model type
                if 'nova' in model_id or 'claude' in model_id:
                    # Nova and Claude use messages format
                    body = {
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "text": f"""
                                        Analyze this RFP/RFI document and extract key information:
                                        
                                        Document: {key}
                                        
                                        Please provide:
                                        1. Key requirements and specifications
                                        2. Submission deadline (if mentioned)
                                        3. Evaluation criteria
                                        4. Technical specifications
                                        5. Document type (RFP/RFI/RFQ)
                                        
                                        Format as JSON with clear sections.
                                        """
                                    }
                                ]
                            }
                        ],
                        "max_tokens": 1000,
                        "temperature": 0.1
                    }
                else:
                    # Titan uses different format
                    body = {
                        "inputText": f"""
                        Analyze this RFP/RFI document: {key}
                        
                        Extract:
                        1. Key requirements
                        2. Deadline
                        3. Evaluation criteria
                        4. Technical specs
                        5. Document type
                        """,
                        "textGenerationConfig": {
                            "maxTokenCount": 1000,
                            "temperature": 0.1
                        }
                    }
                
                # Invoke the model
                response = bedrock.invoke_model(
                    modelId=model_id,
                    body=json.dumps(body)
                )
                
                # Parse response based on model type
                response_body = json.loads(response['body'].read())
                
                if 'nova' in model_id or 'claude' in model_id:
                    analysis_result = response_body['content'][0]['text']
                else:
                    analysis_result = response_body['results'][0]['outputText']
                
                model_used = model_id
                logger.info(f"Successfully processed with model: {model_id}")
                break
                
            except Exception as model_error:
                logger.warning(f"Model {model_id} failed: {str(model_error)}")
                continue
        
        if not analysis_result:
            raise Exception("All models failed to process the document")
        
        # Store results in DynamoDB
        table_name = f'RFP-Metadata-{os.environ.get("ENVIRONMENT", "dev")}'
        table = dynamodb.Table(table_name)
        
        # Create metadata entry
        metadata = {
            'DocumentId': document_id,
            'S3Bucket': bucket,
            'S3Key': key,
            'Status': 'ANALYZED',
            'ProcessedAt': datetime.now().isoformat(),
            'ModelUsed': model_used,
            'NovaAnalysis': analysis_result,
            'DocumentSize': len(document_content),
            'ContentType': 'application/pdf'
        }
        
        # Save to DynamoDB
        table.put_item(Item=metadata)
        
        logger.info(f"Document processed successfully: {document_id}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'status': 'success',
                'documentId': document_id,
                'modelUsed': model_used,
                'message': 'Document processed successfully'
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        
        # Try to save error status to DynamoDB
        try:
            document_id = key.split('/')[-1].split('.')[0] if 'key' in locals() else 'unknown'
            table_name = f'RFP-Metadata-{os.environ.get("ENVIRONMENT", "dev")}'
            table = dynamodb.Table(table_name)
            
            table.put_item(Item={
                'DocumentId': document_id,
                'Status': 'ERROR',
                'ProcessedAt': datetime.now().isoformat(),
                'ErrorMessage': str(e),
                'S3Key': key if 'key' in locals() else 'unknown'
            })
        except:
            pass  # Don't fail if we can't save error status
        
        return {
            'statusCode': 500,
            'body': json.dumps({
                'status': 'error',
                'message': f'Error processing document: {str(e)}'
            })
        }
'''
    
    # Create a temporary directory for the deployment package
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write the updated code to a file
        code_file = os.path.join(temp_dir, 'app.py')
        with open(code_file, 'w') as f:
            f.write(updated_code)
        
        # Create deployment package
        zip_file = os.path.join(temp_dir, 'function.zip')
        with zipfile.ZipFile(zip_file, 'w') as zf:
            zf.write(code_file, 'app.py')
        
        # Read the zip file
        with open(zip_file, 'rb') as f:
            zip_content = f.read()
        
        # Update the Lambda function
        try:
            response = lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zip_content
            )
            print(f"✅ Updated Lambda function: {function_name}")
            return True
        except Exception as e:
            print(f"❌ Error updating Lambda function: {e}")
            return False

def main():
    """Main function"""
    print("🔧 Testing Model Access and Fixing Lambda Function")
    print("=" * 55)
    
    # Test model access
    print("\\n🧪 Testing Bedrock model access...")
    working_models = test_model_access()
    
    if not working_models:
        print("❌ No working models found. Please check Bedrock model access in AWS console.")
        return
    
    print(f"\\n✅ Found {len(working_models)} working models")
    
    # Update Lambda function
    print("\\n🔄 Updating Lambda function with model fallbacks...")
    if update_lambda_function():
        print("✅ Lambda function updated successfully")
    else:
        print("❌ Failed to update Lambda function")
        return
    
    print("\\n" + "=" * 55)
    print("✅ Fix Applied Successfully!")
    print("\\n💡 What was fixed:")
    print("  • Added model fallback logic")
    print("  • Improved error handling")
    print("  • Better DynamoDB integration")
    print("  • Support for multiple model formats")
    
    print("\\n🚀 Next steps:")
    print("  1. Test document upload again")
    print("  2. Check CloudWatch logs for detailed processing")
    print("  3. Verify DynamoDB entries are created")

if __name__ == "__main__":
    main()
