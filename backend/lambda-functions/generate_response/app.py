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
        
        # Create AWS-focused section-specific prompts
        section_prompts = {
            'technical_approach': f"""
            You are an AWS Senior Solutions Architect responding to this RFP. Write a comprehensive Technical Approach section that showcases how AWS services can meet the client's needs:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            As an AWS Senior Solutions Architect, provide a technical approach that:
            1. Maps specific AWS services to client requirements
            2. Proposes a well-architected solution using AWS best practices
            3. Demonstrates deep AWS expertise and service knowledge
            4. Addresses scalability, security, and cost optimization
            5. Includes implementation methodology with AWS tools
            6. Shows innovation with latest AWS services and features
            
            Structure your response with clear headings and AWS service recommendations.
            Write from AWS's perspective as the service provider.
            """,
            
            'past_performance': f"""
            You are an AWS Senior Solutions Architect. Write a compelling Past Performance section showcasing AWS's track record:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            As AWS, highlight our past performance by:
            1. Referencing similar enterprise implementations (create realistic AWS case studies)
            2. Showcasing successful AWS migrations and transformations
            3. Demonstrating AWS's proven track record in the client's industry
            4. Including AWS customer success stories and outcomes
            5. Highlighting AWS certifications, compliance, and security achievements
            6. Showing AWS's global scale and reliability metrics
            
            Write from AWS's corporate perspective with confidence and authority.
            Include specific AWS services and customer success metrics.
            """,
            
            'management_approach': f"""
            You are an AWS Senior Solutions Architect. Write a detailed Management Approach section for AWS's engagement:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            As AWS, describe our management approach including:
            1. AWS Professional Services engagement methodology
            2. AWS Well-Architected Framework implementation
            3. AWS Support tiers and Technical Account Management
            4. AWS Training and Certification programs for client teams
            5. AWS Partner Network integration and support
            6. Project governance using AWS tools and best practices
            7. Change management and AWS adoption strategies
            
            Emphasize AWS's proven methodologies and support structure.
            Show how AWS manages enterprise transformations.
            """,
            
            'executive_summary': f"""
            You are an AWS Senior Solutions Architect writing an Executive Summary for AWS's proposal:
            
            RFP Analysis: {json.dumps(analysis_data, indent=2)}
            
            Custom Instructions: {custom_prompt}
            
            As AWS, create an executive summary that:
            1. Positions AWS as the clear leader in cloud services
            2. Demonstrates understanding of the client's business challenges
            3. Highlights AWS's unique value proposition and competitive advantages
            4. Shows measurable business outcomes and ROI with AWS
            5. Emphasizes AWS's security, compliance, and reliability
            6. Presents a compelling vision for the client's cloud transformation
            
            Write with executive-level authority representing Amazon Web Services.
            Focus on business value and strategic partnership with AWS.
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
