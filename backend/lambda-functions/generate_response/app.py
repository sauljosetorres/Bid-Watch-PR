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
    Generate response sections using Claude AI
    """
    
    try:
        # Parse input parameters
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
        
        logger.info(f"Generating {section_type} response for document: {document_id}")
        
        # Get document analysis from DynamoDB
        table_name = f'RFP-Metadata-{os.environ.get("ENVIRONMENT", "dev")}'
        table = dynamodb.Table(table_name)
        
        response = table.get_item(Key={'DocumentId': document_id})
        
        if 'Item' not in response:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'status': 'error',
                    'message': 'Document not found'
                })
            }
        
        document_data = response['Item']
        analysis = document_data.get('NovaAnalysis', '{}')
        
        # Parse analysis if it's JSON
        try:
            if isinstance(analysis, str) and analysis.startswith('{'):
                analysis_data = json.loads(analysis)
            else:
                analysis_data = {'summary': analysis}
        except:
            analysis_data = {'summary': str(analysis)}
        
        # Create section-specific prompts
        section_prompts = {
            'technical_approach': f"""
            Based on this RFP analysis, write a comprehensive Technical Approach section for a proposal response:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            Please provide a professional technical approach that addresses:
            1. Understanding of requirements
            2. Proposed solution architecture
            3. Implementation methodology
            4. Technical innovations and differentiators
            5. Risk mitigation strategies
            
            Write in a professional, persuasive tone suitable for a formal proposal.
            """,
            
            'past_performance': f"""
            Based on this RFP analysis, write a compelling Past Performance section:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            Create a past performance narrative that includes:
            1. Relevant project examples (create realistic examples)
            2. Similar technical challenges overcome
            3. Client testimonials and outcomes
            4. Lessons learned and improvements
            5. Team experience and qualifications
            
            Make it compelling and directly relevant to the RFP requirements.
            """,
            
            'management_approach': f"""
            Based on this RFP analysis, write a detailed Management Approach section:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            Address these management aspects:
            1. Project management methodology
            2. Team structure and roles
            3. Communication and reporting plans
            4. Quality assurance processes
            5. Timeline and milestone management
            
            Demonstrate strong project management capabilities.
            """,
            
            'executive_summary': f"""
            Based on this RFP analysis, write a compelling Executive Summary:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            Create an executive summary that:
            1. Captures the client's key needs
            2. Highlights our unique value proposition
            3. Summarizes our approach and benefits
            4. Demonstrates understanding of success criteria
            5. Provides a compelling call to action
            
            Keep it concise but impactful, suitable for executive decision-makers.
            """
        }
        
        prompt = section_prompts.get(section_type, section_prompts['technical_approach'])
        
        # Use working Claude model with correct format
        model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 3000,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3
        }
        
        # Generate response with Claude
        response = bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        generated_content = response_body['content'][0]['text']
        
        # Store the generated response in S3
        bucket_name = f'rfp-rfi-responses-{os.environ.get("ENVIRONMENT", "dev")}-530588481136'
        response_key = f'responses/{document_id}/{section_type}.txt'
        
        try:
            s3.put_object(
                Bucket=bucket_name,
                Key=response_key,
                Body=generated_content.encode('utf-8'),
                ContentType='text/plain',
                Metadata={
                    'document-id': document_id,
                    'section-type': section_type,
                    'generated-at': datetime.now().isoformat(),
                    'model-used': model_id
                }
            )
            logger.info(f"Stored response in S3: {response_key}")
        except Exception as s3_error:
            logger.warning(f"Failed to store in S3: {s3_error}")
        
        logger.info(f"Successfully generated {section_type} response using {model_id}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'status': 'success',
                'documentId': document_id,
                'sectionType': section_type,
                'modelUsed': model_id,
                'generatedContent': generated_content,
                'responseLength': len(generated_content),
                'message': f'Successfully generated {section_type} response'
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
