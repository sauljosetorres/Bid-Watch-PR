"""
Base Agent Class - Common functionality for all specialized agents
"""
import json
import boto3
import requests
import logging
from datetime import datetime
import PyPDF2
import io

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class BaseRFPAgent:
    def __init__(self, agent_type):
        self.agent_type = agent_type
        self.bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        self.s3 = boto3.client('s3')
        
    def download_pdf_from_source(self, source_url):
        """Download PDF from source URL"""
        try:
            logger.info(f"Downloading PDF from: {source_url}")
            
            # Handle different URL patterns
            if 'asg.pr.gov' in source_url:
                return self._download_from_pr_gov(source_url)
            else:
                # Direct PDF download
                response = requests.get(source_url, timeout=30)
                response.raise_for_status()
                return response.content
                
        except Exception as e:
            logger.error(f"PDF download error: {str(e)}")
            raise Exception(f"Failed to download PDF: {str(e)}")
    
    def _download_from_pr_gov(self, source_url):
        """Handle PR government portal PDF extraction"""
        # This would use Selenium/Playwright for complex navigation
        # For now, return mock implementation
        logger.warning("PR Gov portal requires browser automation - using fallback")
        return b"Mock PDF content for development"
    
    def extract_pdf_content(self, pdf_content):
        """Extract text content from PDF"""
        try:
            pdf_file = io.BytesIO(pdf_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text_content = ""
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
            
            return {
                'text': text_content,
                'pages': len(pdf_reader.pages),
                'extracted_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"PDF extraction error: {str(e)}")
            return {
                'text': "Error extracting PDF content",
                'pages': 0,
                'error': str(e)
            }
    
    def call_bedrock_claude(self, prompt, max_tokens=4000):
        """Call Claude via Bedrock"""
        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            response = self.bedrock.invoke_model(
                modelId="anthropic.claude-3-haiku-20240307-v1:0",
                body=json.dumps(body)
            )
            
            result = json.loads(response['body'].read())
            return result['content'][0]['text']
            
        except Exception as e:
            logger.error(f"Bedrock error: {str(e)}")
            raise Exception(f"AI generation failed: {str(e)}")
    
    def save_to_s3(self, content, key):
        """Save content to S3"""
        try:
            self.s3.put_object(
                Bucket='rfp-rfi-documents-dev-530588481136',
                Key=key,
                Body=content,
                ContentType='application/json'
            )
            return f"s3://rfp-rfi-documents-dev-530588481136/{key}"
        except Exception as e:
            logger.error(f"S3 save error: {str(e)}")
            return None
    
    def process_request(self, event):
        """Main processing method - to be overridden by specialized agents"""
        raise NotImplementedError("Subclasses must implement process_request")
