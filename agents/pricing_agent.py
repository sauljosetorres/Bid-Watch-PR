"""
Pricing Agent - Generates cost analysis and financial benefits
"""
import json
import logging
from base_agent import BaseRFPAgent
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class PricingAgent(BaseRFPAgent):
    def __init__(self):
        super().__init__("pricing")
        
    def process_request(self, event):
        """Process pricing analysis request"""
        try:
            source_url = event['source_url']
            bid_number = event['bid_number']
            
            # Step 1: Download and extract PDF
            pdf_content = self.download_pdf_from_source(source_url)
            extracted_data = self.extract_pdf_content(pdf_content)
            
            # Step 2: Generate pricing analysis
            prompt = self._build_pricing_prompt(extracted_data, bid_number)
            ai_response = self.call_bedrock_claude(prompt, max_tokens=3000)
            
            # Step 3: Structure response
            response_data = {
                'response_id': f"pricing-{bid_number}-{int(datetime.now().timestamp())}",
                'response_type': 'pricing',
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
                        "Cost Structure",
                        "ROI Analysis",
                        "Cost Optimization",
                        "Government Pricing Benefits"
                    ],
                    'word_count': len(ai_response.split()),
                    'estimated_pages': "2-3"
                }
            }
            
            # Step 4: Save to S3
            s3_key = f"responses/pricing/{bid_number}/{response_data['response_id']}.json"
            self.save_to_s3(json.dumps(response_data), s3_key)
            
            return response_data
            
        except Exception as e:
            logger.error(f"Pricing Agent error: {str(e)}")
            raise
    
    def _build_pricing_prompt(self, extracted_data, bid_number):
        """Build prompt for pricing analysis"""
        return f"""
You are an AWS Senior Solutions Architect providing cost analysis and financial benefits for bid {bid_number}.

PDF CONTENT ANALYSIS:
{extracted_data['text'][:2500]}...

Provide a comprehensive pricing and cost benefits analysis:

1. COST STRUCTURE
- AWS services cost breakdown
- Implementation and professional services costs
- Ongoing operational costs
- Support and maintenance costs
- Training and knowledge transfer costs

2. ROI ANALYSIS
- Cost savings vs current state
- Efficiency gains and productivity improvements
- Risk reduction benefits
- Scalability cost advantages
- Time-to-market improvements

3. COST OPTIMIZATION STRATEGIES
- Right-sizing recommendations
- Reserved instance opportunities
- Spot instance usage where applicable
- Auto-scaling cost benefits
- Data lifecycle management savings

4. GOVERNMENT PRICING BENEFITS
- AWS government pricing advantages
- Volume discount opportunities
- Long-term commitment benefits
- Educational or non-profit discounts if applicable
- Cost transparency and predictability

Include specific cost ranges where appropriate and emphasize the total cost of ownership (TCO) advantages of the AWS solution.
"""

def lambda_handler(event, context):
    """Lambda entry point"""
    try:
        agent = PricingAgent()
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
