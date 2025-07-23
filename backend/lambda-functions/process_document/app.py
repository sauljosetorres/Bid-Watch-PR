import json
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
    Process uploaded RFP/RFI documents using Amazon Nova
    """
    
    try:
        # Extract document information from S3 event
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        logger.info(f"Processing document: s3://{bucket}/{key}")
        
        # Get document content from S3
        response = s3.get_object(Bucket=bucket, Key=key)
        document_content = response['Body'].read()
        
        # Process with Amazon Nova Pro
        nova_response = bedrock.invoke_model(
            modelId='amazon.nova-pro-v1:0',
            body=json.dumps({
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "text": f"""
                                Analyze this RFP/RFI document and extract the following information:
                                1. Key requirements and specifications
                                2. Submission deadline
                                3. Evaluation criteria
                                4. Technical specifications
                                5. Compliance requirements
                                6. Contact information
                                
                                Document location: s3://{bucket}/{key}
                                
                                Please provide a structured analysis in JSON format.
                                """
                            }
                        ]
                    }
                ],
                "inferenceConfig": {
                    "maxTokens": 4000,
                    "temperature": 0.1,
                    "topP": 0.9
                }
            })
        )
        
        # Parse Nova response
        nova_result = json.loads(nova_response['body'].read())
        analysis_text = nova_result['output']['message']['content'][0]['text']
        
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Store metadata in DynamoDB
        table = dynamodb.Table(f'RFP-Metadata-{os.environ.get("ENVIRONMENT", "dev")}')
        table.put_item(
            Item={
                'DocumentId': document_id,
                'CreatedDate': datetime.now().isoformat(),
                'S3Bucket': bucket,
                'S3Key': key,
                'FileName': key.split('/')[-1],
                'NovaAnalysis': analysis_text,
                'Status': 'ANALYZED',
                'ProcessedAt': datetime.now().isoformat()
            }
        )
        
        logger.info(f"Successfully processed document {document_id}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'documentId': document_id,
                'status': 'success',
                'analysis': analysis_text,
                'message': 'Document processed successfully'
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        
        return {
            'statusCode': 500,
            'body': json.dumps({
                'status': 'error',
                'message': f'Error processing document: {str(e)}'
            })
        }
