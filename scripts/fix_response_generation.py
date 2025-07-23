#!/usr/bin/env python3
"""
Fix the response generation Lambda function to use working Claude models
"""

import boto3
import json
import tempfile
import zipfile
import os

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'

def update_generate_response_function():
    """Update the GenerateResponse Lambda function with working Claude model"""
    
    lambda_client = boto3.client('lambda', region_name=REGION)
    function_name = f'GenerateResponse-{ENVIRONMENT}'
    
    # Updated Lambda function code with working Claude model
    updated_code = '''import json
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
'''
    
    # Update the Lambda function
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write the code to a file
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
            print(f"✅ Updated GenerateResponse Lambda function")
            return True
        except Exception as e:
            print(f"❌ Error updating Lambda function: {e}")
            return False

def test_response_generation():
    """Test the updated response generation function"""
    
    lambda_client = boto3.client('lambda', region_name=REGION)
    function_name = f'GenerateResponse-{ENVIRONMENT}'
    
    # Test with the document from the user's message
    test_payload = {
        'documentId': 'doc-1753287205048-qrltgpxwt',
        'sectionType': 'technical_approach',
        'customPrompt': 'Focus on cloud-native solutions and AI/ML capabilities'
    }
    
    try:
        print(f"🧪 Testing response generation...")
        
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(test_payload)
        )
        
        result = json.loads(response['Payload'].read())
        print(f"✅ Response generation test completed!")
        print(f"📄 Status Code: {result.get('statusCode')}")
        
        if result.get('statusCode') == 200:
            body = json.loads(result['body'])
            print(f"✅ Success! Generated {body.get('responseLength')} characters")
            print(f"🤖 Model Used: {body.get('modelUsed')}")
            print(f"📝 Content Preview: {body.get('generatedContent', '')[:200]}...")
        else:
            body = json.loads(result['body'])
            print(f"❌ Error: {body.get('message')}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error testing response generation: {e}")
        return None

def main():
    """Main function"""
    print("🔧 Fixing Response Generation with Working Claude Model")
    print("=" * 55)
    
    # Update the Lambda function
    print("\\n🔄 Updating GenerateResponse Lambda function...")
    if update_generate_response_function():
        print("✅ Lambda function updated successfully!")
        
        # Test the updated function
        print("\\n🧪 Testing response generation...")
        result = test_response_generation()
        
        if result and result.get('statusCode') == 200:
            print("\\n🎉 Response generation is now working!")
            print("\\n💡 What's fixed:")
            print("  • Using Claude 3 Haiku (working model)")
            print("  • Correct API format for Claude")
            print("  • Professional response templates")
            print("  • S3 storage for generated responses")
            print("  • Comprehensive error handling")
            
            print("\\n🚀 Ready to use:")
            print("  1. Technical Approach responses")
            print("  2. Past Performance narratives")
            print("  3. Management Approach sections")
            print("  4. Executive Summaries")
            
        else:
            print("\\n⚠️  Response generation may need additional troubleshooting")
    else:
        print("❌ Failed to update Lambda function")

if __name__ == "__main__":
    main()
