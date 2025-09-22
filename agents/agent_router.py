"""
Agent Router - Routes RFP requests to specialized AI agents
"""
import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """Route requests to specialized agents based on response type"""
    
    try:
        # Parse request
        body = json.loads(event.get('body', '{}'))
        response_type = body.get('response_type')
        source_url = body.get('source_url')
        bid_number = body.get('bid_number')
        
        logger.info(f"Routing request for {bid_number}, type: {response_type}")
        
        # Agent mapping
        agent_map = {
            'full': 'complete-rfp-agent',
            'executive_summary': 'executive-summary-agent',
            'technical_approach': 'technical-approach-agent',
            'clarification_questions': 'clarification-questions-agent',
            'pricing': 'pricing-agent'
        }
        
        if response_type not in agent_map:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': f'Unknown response type: {response_type}'})
            }
        
        # Invoke specialized agent
        lambda_client = boto3.client('lambda')
        agent_function = agent_map[response_type]
        
        agent_payload = {
            'source_url': source_url,
            'bid_number': bid_number,
            'response_type': response_type,
            'context': body
        }
        
        response = lambda_client.invoke(
            FunctionName=agent_function,
            InvocationType='RequestResponse',
            Payload=json.dumps(agent_payload)
        )
        
        result = json.loads(response['Payload'].read())
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Content-Type': 'application/json'
            },
            'body': json.dumps(result)
        }
        
    except Exception as e:
        logger.error(f"Router error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
