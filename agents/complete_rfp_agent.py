"""
Complete RFP Agent - Generates comprehensive RFP responses
"""
import json
import logging
from base_agent import BaseRFPAgent
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class CompleteRFPAgent(BaseRFPAgent):
    def __init__(self):
        super().__init__("complete_rfp")
        
    def process_request(self, event):
        """Process complete RFP response request"""
        try:
            source_url = event['source_url']
            bid_number = event['bid_number']
            
            # Step 1: Download and extract PDF
            pdf_content = self.download_pdf_from_source(source_url)
            extracted_data = self.extract_pdf_content(pdf_content)
            
            # Step 2: Generate comprehensive response
            prompt = self._build_complete_rfp_prompt(extracted_data, bid_number)
            ai_response = self.call_bedrock_claude(prompt, max_tokens=8000)
            
            # Step 3: Structure response
            response_data = {
                'response_id': f"complete-{bid_number}-{int(datetime.now().timestamp())}",
                'response_type': 'full',
                'bid_number': bid_number,
                'generated_at': datetime.utcnow().isoformat(),
                'agent_type': self.agent_type,
                'pdf_analysis': {
                    'pages_processed': extracted_data['pages'],
                    'content_length': len(extracted_data['text'])
                },
                'response': {
                    'content': ai_response,
                    'sections': [
                        "Executive Summary",
                        "Technical Approach", 
                        "AWS Services Proposed",
                        "Implementation Timeline",
                        "Compliance & Security",
                        "Cost Benefits",
                        "Company Qualifications"
                    ],
                    'word_count': len(ai_response.split()),
                    'estimated_pages': "8-12"
                }
            }
            
            # Step 4: Save to S3
            s3_key = f"responses/complete/{bid_number}/{response_data['response_id']}.json"
            self.save_to_s3(json.dumps(response_data), s3_key)
            
            return response_data
            
        except Exception as e:
            logger.error(f"Complete RFP Agent error: {str(e)}")
            raise
    
    def _build_complete_rfp_prompt(self, extracted_data, bid_number):
        """Build prompt for comprehensive RFP response"""
        return f"""
You are an AWS Senior Solutions Architect preparing a comprehensive RFP response for bid {bid_number}.

PDF CONTENT ANALYSIS:
{extracted_data['text'][:3000]}...

Generate a complete, professional RFP response with these sections:

1. EXECUTIVE SUMMARY
- High-level solution overview
- Key value propositions
- Strategic benefits

2. TECHNICAL APPROACH
- Detailed AWS architecture
- Implementation methodology
- Integration strategy

3. AWS SERVICES PROPOSED
- Core services and justification
- Service configurations
- Scalability considerations

4. IMPLEMENTATION TIMELINE
- Project phases
- Key milestones
- Delivery schedule

5. COMPLIANCE & SECURITY
- Security framework
- Compliance requirements
- Risk mitigation

6. COST BENEFITS
- ROI analysis
- Cost optimization
- Government pricing advantages

7. COMPANY QUALIFICATIONS
- Relevant experience
- Team expertise
- AWS certifications

Format as a professional proposal document. Be specific about AWS services and provide concrete implementation details.
"""

def lambda_handler(event, context):
    """Lambda entry point"""
    try:
        agent = CompleteRFPAgent()
        result = agent.process_request(event)
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
        
    except Exception as e:
        logger.error(f"Lambda error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
