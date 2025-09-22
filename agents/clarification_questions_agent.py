"""
Clarification Questions Agent - Generates strategic questions for better understanding
"""
import json
import logging
from base_agent import BaseRFPAgent
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class ClarificationQuestionsAgent(BaseRFPAgent):
    def __init__(self):
        super().__init__("clarification_questions")
        
    def process_request(self, event):
        """Process clarification questions request"""
        try:
            source_url = event['source_url']
            bid_number = event['bid_number']
            
            # Step 1: Download and extract PDF
            pdf_content = self.download_pdf_from_source(source_url)
            extracted_data = self.extract_pdf_content(pdf_content)
            
            # Step 2: Generate clarification questions
            prompt = self._build_questions_prompt(extracted_data, bid_number)
            ai_response = self.call_bedrock_claude(prompt, max_tokens=4000)
            
            # Step 3: Structure response
            response_data = {
                'response_id': f"questions-{bid_number}-{int(datetime.now().timestamp())}",
                'response_type': 'clarification_questions',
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
                        "Technical Requirements",
                        "Project Scope",
                        "System Integrations",
                        "Compliance & Security",
                        "Timeline & Budget",
                        "Success Criteria"
                    ],
                    'word_count': len(ai_response.split()),
                    'estimated_pages': "2-3"
                }
            }
            
            # Step 4: Save to S3
            s3_key = f"responses/questions/{bid_number}/{response_data['response_id']}.json"
            self.save_to_s3(json.dumps(response_data), s3_key)
            
            return response_data
            
        except Exception as e:
            logger.error(f"Clarification Questions Agent error: {str(e)}")
            raise
    
    def _build_questions_prompt(self, extracted_data, bid_number):
        """Build prompt for clarification questions"""
        return f"""
You are an AWS Senior Solutions Architect analyzing bid {bid_number} to identify areas needing clarification.

PDF CONTENT ANALYSIS:
{extracted_data['text'][:3000]}...

Generate strategic clarification questions organized by category:

1. TECHNICAL REQUIREMENTS
- Specific technology preferences or constraints
- Performance and scalability requirements
- Integration requirements with existing systems
- Data volume and processing needs

2. PROJECT SCOPE
- Scope boundaries and exclusions
- Deliverable expectations
- Acceptance criteria
- Change management process

3. SYSTEM INTEGRATIONS
- Existing systems to integrate with
- Data migration requirements
- API specifications and standards
- Third-party system dependencies

4. COMPLIANCE & SECURITY
- Specific compliance frameworks required
- Security standards and certifications
- Data residency and sovereignty requirements
- Audit and reporting needs

5. TIMELINE & BUDGET
- Project timeline flexibility
- Budget constraints and approval process
- Resource availability from client side
- Go-live date criticality

6. SUCCESS CRITERIA
- Key performance indicators
- Success metrics and measurement
- User adoption expectations
- Long-term support requirements

Format as professional questions that demonstrate deep understanding and help refine the solution approach.
"""

def lambda_handler(event, context):
    """Lambda entry point"""
    try:
        agent = ClarificationQuestionsAgent()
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
