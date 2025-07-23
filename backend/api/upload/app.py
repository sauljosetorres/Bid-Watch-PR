import json
import boto3
import base64
import uuid
import os
from datetime import datetime
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
s3 = boto3.client('s3')
lambda_client = boto3.client('lambda')

def lambda_handler(event, context):
    """
    API Gateway handler for document upload
    """
    
    try:
        # Handle CORS preflight
        if event['httpMethod'] == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type, X-Amz-Date, Authorization, X-Api-Key'
                },
                'body': ''
            }
        
        # Parse multipart form data (simplified for demo)
        if 'body' not in event or not event['body']:
            return {
                'statusCode': 400,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'No file provided'})
            }
        
        # Decode base64 body
        file_content = base64.b64decode(event['body'])
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"uploads/{file_id}.pdf"
        
        # Upload to S3
        bucket_name = f"rfp-rfi-documents-{os.environ.get('ENVIRONMENT', 'dev')}-{context.invoked_function_arn.split(':')[4]}"
        
        s3.put_object(
            Bucket=bucket_name,
            Key=filename,
            Body=file_content,
            ContentType='application/pdf',
            Metadata={
                'uploaded_at': datetime.now().isoformat(),
                'file_id': file_id
            }
        )
        
        # Invoke processing function
        process_function_name = f"ProcessRFPDocument-{os.environ.get('ENVIRONMENT', 'dev')}"
        
        # Create S3 event structure for processing function
        s3_event = {
            'Records': [{
                's3': {
                    'bucket': {'name': bucket_name},
                    'object': {'key': filename}
                }
            }]
        }
        
        # Invoke processing function asynchronously
        lambda_client.invoke(
            FunctionName=process_function_name,
            InvocationType='Event',  # Async
            Payload=json.dumps(s3_event)
        )
        
        logger.info(f"Document uploaded and processing started: {file_id}")
        
        return {
            'statusCode': 200,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({
                'documentId': file_id,
                'filename': filename,
                'status': 'uploaded',
                'message': 'Document uploaded successfully and processing started'
            })
        }
        
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({
                'error': f'Error uploading document: {str(e)}'
            })
        }
