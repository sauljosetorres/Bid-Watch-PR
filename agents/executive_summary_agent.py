"""
Executive Summary Agent - Generates high-level executive summaries
"""
import json
import logging
from base_agent import BaseRFPAgent
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class ExecutiveSummaryAgent(BaseRFPAgent):
    def __init__(self):
        super().__init__("executive_summary")
        
    def process_request(self, event):
        """Process executive summary request"""
        try:
            source_url = event['source_url']
            bid_number = event['bid_number']
            
            # Step 1: Download and extract PDF
            pdf_content = self.download_pdf_from_source(source_url)
            extracted_data = self.extract_pdf_content(pdf_content)
            
            # Step 2: Generate executive summary
            prompt = self._build_executive_prompt(extracted_data, bid_number)
            ai_response = self.call_bedrock_claude(prompt, max_tokens=2000)
            
            # Step 3: Structure response
            response_data = {
                'response_id': f"exec-{bid_number}-{int(datetime.now().timestamp())}",
                'response_type': 'executive_summary',
                'bid_number': bid_number,
                'generated_at': datetime.utcnow().isoformat(),
                'agent_type': self.agent_type,
                'pdf_analysis': {
                    'pages_processed': extracted_data['pages'],
                    'content_length': len(extracted_data['text'])
                },
                'response': {
                    'content': ai_response,
                    'sections': ["Executive Summary"],
                    'word_count': len(ai_response.split()),
                    'estimated_pages': "1-2"
                }
            }
            
            # Step 4: Save to S3
            s3_key = f"responses/executive/{bid_number}/{response_data['response_id']}.json"
            self.save_to_s3(json.dumps(response_data), s3_key)
            
            return response_data
            
        except Exception as e:
            logger.error(f"Executive Summary Agent error: {str(e)}")
            raise
    
    def _build_executive_prompt(self, extracted_data, bid_number):
        """Build prompt for executive summary"""
        return f"""
You are an AWS Senior Solutions Architect creating an executive summary for decision makers regarding bid {bid_number}.

PDF CONTENT ANALYSIS:
{extracted_data['text'][:2000]}...

Create a concise, high-impact executive summary that includes:

1. OPPORTUNITY OVERVIEW
- Brief description of the requirement
- Strategic importance

2. PROPOSED SOLUTION
- High-level AWS solution approach
- Key differentiators

3. BUSINESS VALUE
- Primary benefits and outcomes
- ROI and cost savings potential

4. IMPLEMENTATION CONFIDENCE
- Why we're the right partner
- Success factors

5. NEXT STEPS
- Recommended actions
- Timeline expectations

Keep it executive-level: strategic, concise, and focused on business value. Target 1-2 pages maximum.
"""

def lambda_handler(event, context):
    """Lambda entry point"""
    try:
        agent = ExecutiveSummaryAgent()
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
