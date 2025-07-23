#!/usr/bin/env python3
"""
Enable Bedrock models and create a simple fallback Lambda function
"""

import boto3
import json

# Configuration
ENVIRONMENT = 'dev'
REGION = 'us-east-1'

def create_simple_lambda_function():
    """Create a simple Lambda function that works without Bedrock for testing"""
    
    lambda_client = boto3.client('lambda', region_name=REGION)
    function_name = f'ProcessRFPDocument-{ENVIRONMENT}'
    
    # Simple Lambda function that creates a mock analysis
    simple_code = '''import json
import boto3
import uuid
import os
from datetime import datetime
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

def lambda_handler(event, context):
    """
    Process uploaded RFP/RFI documents with mock analysis (Bedrock models not enabled)
    """
    
    try:
        # Extract document information from S3 event
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        logger.info(f"Processing document: s3://{bucket}/{key}")
        
        # Get document metadata from S3
        response = s3.head_object(Bucket=bucket, Key=key)
        file_size = response['ContentLength']
        
        # Extract document ID from key
        document_id = key.split('/')[-1].split('.')[0]
        
        # Create mock analysis (since Bedrock models are not enabled)
        mock_analysis = {
            "document_type": "RFP",
            "key_requirements": [
                "Technical approach and methodology",
                "Past performance examples and references", 
                "Project management and team structure",
                "Cost proposal and timeline"
            ],
            "submission_deadline": "2025-02-15",
            "evaluation_criteria": [
                "Technical merit and approach (40%)",
                "Cost effectiveness and value (30%)",
                "Past performance and experience (30%)"
            ],
            "technical_specifications": [
                "Cloud-based solution preferred",
                "AI/ML capabilities required",
                "Scalable architecture",
                "Security and compliance requirements"
            ],
            "compliance_requirements": [
                "SOC 2 Type II certification",
                "GDPR compliance",
                "Data encryption at rest and in transit"
            ],
            "contact_information": {
                "contracting_officer": "procurement@agency.gov",
                "technical_contact": "technical@agency.gov"
            },
            "note": "This is a mock analysis. Enable Bedrock models for AI-powered analysis."
        }
        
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
            'ModelUsed': 'mock-analysis',
            'NovaAnalysis': json.dumps(mock_analysis),
            'DocumentSize': file_size,
            'ContentType': 'application/pdf',
            'Note': 'Mock analysis - Enable Bedrock models for AI processing'
        }
        
        # Save to DynamoDB
        table.put_item(Item=metadata)
        
        logger.info(f"Document processed successfully with mock analysis: {document_id}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'status': 'success',
                'documentId': document_id,
                'modelUsed': 'mock-analysis',
                'message': 'Document processed with mock analysis. Enable Bedrock models for AI processing.',
                'analysis': mock_analysis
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
    
    # Update the Lambda function with simple code
    import tempfile
    import zipfile
    import os
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write the code to a file
        code_file = os.path.join(temp_dir, 'app.py')
        with open(code_file, 'w') as f:
            f.write(simple_code)
        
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
            print(f"✅ Updated Lambda function with mock analysis: {function_name}")
            return True
        except Exception as e:
            print(f"❌ Error updating Lambda function: {e}")
            return False

def print_bedrock_instructions():
    """Print instructions for enabling Bedrock models"""
    
    print("\\n📋 How to Enable Bedrock Models:")
    print("=" * 50)
    print("1. Go to AWS Console → Amazon Bedrock")
    print("2. Navigate to 'Model access' in the left sidebar")
    print("3. Click 'Request model access'")
    print("4. Enable the following models:")
    print("   • Amazon Nova Lite")
    print("   • Amazon Nova Pro") 
    print("   • Amazon Titan Text Express")
    print("   • Anthropic Claude 3 Haiku")
    print("5. Submit the request (usually approved instantly)")
    print("6. Wait for 'Access granted' status")
    print("\\n🔗 Direct link:")
    print(f"https://console.aws.amazon.com/bedrock/home?region={REGION}#/modelaccess")

def main():
    """Main function"""
    print("🔧 Creating Mock Analysis Lambda Function")
    print("=" * 50)
    
    print("\\n⚠️  Bedrock models are not enabled in your account.")
    print("Creating a temporary solution with mock analysis...")
    
    # Update Lambda function with mock analysis
    if create_simple_lambda_function():
        print("\\n✅ Lambda function updated successfully!")
        print("\\n💡 What this provides:")
        print("  • Document upload and processing works")
        print("  • Mock RFP analysis with realistic structure")
        print("  • DynamoDB entries are created properly")
        print("  • Full workflow testing capability")
        
        print("\\n🚀 Test your document now:")
        print(f"  Document ID: doc-1753285928801-drayu7llb")
        print("  Status: Ready for reprocessing")
        
        # Print Bedrock instructions
        print_bedrock_instructions()
        
        print("\\n🔄 After enabling Bedrock models:")
        print("  • Run the fix script again to enable AI analysis")
        print("  • Lambda function will use real Amazon Nova/Claude")
        print("  • Get actual AI-powered RFP analysis")
        
    else:
        print("❌ Failed to update Lambda function")

if __name__ == "__main__":
    main()
