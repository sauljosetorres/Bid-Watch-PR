"""
Technical Approach Agent - Generates detailed technical solutions
"""
import json
import logging
from base_agent import BaseRFPAgent
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class TechnicalApproachAgent(BaseRFPAgent):
    def __init__(self):
        super().__init__("technical_approach")
        
    def process_request(self, event):
        """Process technical approach request"""
        try:
            source_url = event['source_url']
            bid_number = event['bid_number']
            
            # Step 1: Download and extract PDF
            pdf_content = self.download_pdf_from_source(source_url)
            extracted_data = self.extract_pdf_content(pdf_content)
            
            # Step 2: Generate technical approach
            prompt = self._build_technical_prompt(extracted_data, bid_number)
            ai_response = self.call_bedrock_claude(prompt, max_tokens=6000)
            
            # Step 3: Structure response
            response_data = {
                'response_id': f"tech-{bid_number}-{int(datetime.now().timestamp())}",
                'response_type': 'technical_approach',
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
                        "Solution Architecture",
                        "Implementation Phases",
                        "Technical Requirements",
                        "Integration Approach",
                        "Security Measures"
                    ],
                    'word_count': len(ai_response.split()),
                    'estimated_pages': "3-5"
                }
            }
            
            # Step 4: Save to S3
            s3_key = f"responses/technical/{bid_number}/{response_data['response_id']}.json"
            self.save_to_s3(json.dumps(response_data), s3_key)
            
            return response_data
            
        except Exception as e:
            logger.error(f"Technical Approach Agent error: {str(e)}")
            raise
    
    def _build_technical_prompt(self, extracted_data, bid_number):
        """Build prompt for technical approach"""
        return f"""
You are an AWS Senior Solutions Architect designing a detailed technical solution for bid {bid_number}.

PDF CONTENT ANALYSIS:
{extracted_data['text'][:3000]}...

Provide a comprehensive technical approach covering:

1. SOLUTION ARCHITECTURE
- High-level AWS architecture diagram description
- Core services and their roles
- Data flow and system interactions
- Scalability and availability design

2. IMPLEMENTATION PHASES
- Phase 1: Foundation setup
- Phase 2: Core implementation
- Phase 3: Integration and testing
- Phase 4: Go-live and optimization

3. TECHNICAL REQUIREMENTS ANALYSIS
- Functional requirements mapping
- Non-functional requirements (performance, security)
- Compliance requirements
- Integration requirements

4. INTEGRATION APPROACH
- Existing system integration strategy
- API design and data exchange
- Migration approach if applicable
- Testing and validation methods

5. SECURITY MEASURES
- AWS security services implementation
- Data protection strategies
- Access control and identity management
- Monitoring and incident response

Be specific about AWS services, configurations, and implementation details. Include technical justifications for architectural decisions.
"""

def lambda_handler(event, context):
    """Lambda entry point"""
    try:
        agent = TechnicalApproachAgent()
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
