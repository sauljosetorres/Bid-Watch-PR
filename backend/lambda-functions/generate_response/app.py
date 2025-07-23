import json
import boto3
import os
from datetime import datetime
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
bedrock = boto3.client('bedrock-runtime')
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

def lambda_handler(event, context):
    """
    Generate RFP responses using Claude 4
    """
    
    try:
        # Extract parameters from event
        document_id = event.get('documentId')
        section_type = event.get('sectionType', 'technical_approach')
        custom_prompt = event.get('customPrompt', '')
        
        if not document_id:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'status': 'error',
                    'message': 'documentId is required'
                })
            }
        
        logger.info(f"Generating {section_type} response for document {document_id}")
        
        # Retrieve document analysis from DynamoDB
        table = dynamodb.Table(f'RFP-Metadata-{os.environ.get("ENVIRONMENT", "dev")}')
        response = table.get_item(
            Key={
                'DocumentId': document_id
            }
        )
        
        if 'Item' not in response:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'status': 'error',
                    'message': 'Document not found'
                })
            }
        
        document_data = response['Item']
        nova_analysis = document_data.get('NovaAnalysis', '')
        
        # Define section-specific prompts
        section_prompts = {
            'technical_approach': """
            Generate a comprehensive technical approach section that addresses all technical requirements.
            Include methodology, implementation strategy, and technical solutions.
            """,
            'past_performance': """
            Generate a past performance section highlighting relevant experience and successful projects.
            Include specific examples and quantifiable results.
            """,
            'management_approach': """
            Generate a management approach section detailing project management methodology,
            team structure, and quality assurance processes.
            """,
            'executive_summary': """
            Generate an executive summary that provides a high-level overview of our proposal,
            key differentiators, and value proposition.
            """
        }
        
        base_prompt = section_prompts.get(section_type, section_prompts['technical_approach'])
        
        # Generate response with Claude 3.5 Sonnet v2
        claude_response = bedrock.invoke_model(
            modelId='anthropic.claude-3-5-sonnet-20241022-v2:0',
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4000,
                "temperature": 0.3,
                "messages": [
                    {
                        "role": "user",
                        "content": f"""
                        Based on this RFP/RFI analysis: {nova_analysis}
                        
                        {base_prompt}
                        
                        {custom_prompt if custom_prompt else ''}
                        
                        Company Context: We are a leading technology consulting firm specializing in:
                        - Cloud solutions and AWS services
                        - AI/ML implementation and optimization
                        - Digital transformation initiatives
                        - Enterprise software development
                        - Cybersecurity and compliance
                        
                        Requirements:
                        - Address all requirements mentioned in the analysis
                        - Use professional, persuasive language
                        - Include specific examples and methodologies
                        - Ensure compliance with stated evaluation criteria
                        - Format with clear headings and bullet points
                        - Demonstrate our unique value proposition
                        
                        Generate a comprehensive {section_type.replace('_', ' ').title()} section.
                        """
                    }
                ]
            })
        )
        
        # Parse Claude response
        claude_result = json.loads(claude_response['body'].read())
        generated_content = claude_result['content'][0]['text']
        
        # Update DynamoDB with generated content
        update_expression = f'SET {section_type}_response = :content, {section_type}_generated_at = :timestamp'
        expression_values = {
            ':content': generated_content,
            ':timestamp': datetime.now().isoformat()
        }
        
        table.update_item(
            Key={'DocumentId': document_id},
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values
        )
        
        # Optionally save to S3 for backup
        s3_key = f"responses/{document_id}/{section_type}.txt"
        s3.put_object(
            Bucket=f"rfp-rfi-responses-{context.function_name.split('-')[-1]}",
            Key=s3_key,
            Body=generated_content,
            ContentType='text/plain'
        )
        
        logger.info(f"Successfully generated {section_type} response for document {document_id}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'documentId': document_id,
                'sectionType': section_type,
                'generatedContent': generated_content,
                'status': 'success',
                's3Location': s3_key,
                'generatedAt': datetime.now().isoformat()
            })
        }
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        
        return {
            'statusCode': 500,
            'body': json.dumps({
                'status': 'error',
                'message': f'Error generating response: {str(e)}'
            })
        }
