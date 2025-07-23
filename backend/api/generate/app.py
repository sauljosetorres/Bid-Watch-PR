import json
import boto3
import os
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
lambda_client = boto3.client('lambda')

def lambda_handler(event, context):
    """
    API Gateway handler for response generation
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
        
        # Parse request body
        if 'body' not in event or not event['body']:
            return {
                'statusCode': 400,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'Request body required'})
            }
        
        request_data = json.loads(event['body'])
        
        # Validate required fields
        if 'documentId' not in request_data:
            return {
                'statusCode': 400,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'documentId is required'})
            }
        
        document_id = request_data['documentId']
        section_type = request_data.get('sectionType', 'technical_approach')
        custom_prompt = request_data.get('customPrompt', '')
        
        # Invoke generation function
        generate_function_name = f"GenerateResponse-{os.environ.get('ENVIRONMENT', 'dev')}"
        
        payload = {
            'documentId': document_id,
            'sectionType': section_type,
            'customPrompt': custom_prompt
        }
        
        # Invoke generation function synchronously
        response = lambda_client.invoke(
            FunctionName=generate_function_name,
            InvocationType='RequestResponse',  # Sync
            Payload=json.dumps(payload)
        )
        
        # Parse response
        response_payload = json.loads(response['Payload'].read())
        
        if response['StatusCode'] == 200:
            # Parse the nested response
            if 'body' in response_payload:
                result = json.loads(response_payload['body'])
            else:
                result = response_payload
            
            logger.info(f"Response generated successfully for document: {document_id}")
            
            return {
                'statusCode': 200,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps(result)
            }
        else:
            logger.error(f"Generation function failed: {response_payload}")
            return {
                'statusCode': 500,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({
                    'error': 'Response generation failed',
                    'details': response_payload
                })
            }
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({
                'error': f'Error generating response: {str(e)}'
            })
        }
