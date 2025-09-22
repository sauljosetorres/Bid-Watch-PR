"""
Enhanced BidWatch Analyzer Lambda Function
Updated with infrastructure technology keywords and expanded criteria
"""

import json
import boto3
import logging
import os
import re
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Enhanced Nova prompt with infrastructure focus
ENHANCED_NOVA_PROMPT = """
You are an AWS solutions architect analyzing government procurement opportunities in Puerto Rico.

ENHANCED ANALYSIS CRITERIA:
Focus on infrastructure technology opportunities including servers, networking equipment, and technology infrastructure modernization.

AUCTION DATA TO ANALYZE:
{auction_data}

SCORING FRAMEWORK (1-10 scale):
1. **Infrastructure Modernization Potential (35% weight)**:
   - Server/hardware replacement: 8-10 points
   - Network infrastructure upgrades: 7-9 points  
   - Datacenter modernization: 8-10 points
   - Legacy system migration: 6-8 points

2. **AWS Service Alignment (30% weight)**:
   - Perfect AWS fit (EC2, VPC, Direct Connect): 9-10 points
   - Good AWS alignment: 7-8 points
   - Moderate alignment: 5-6 points

3. **Business Impact (20% weight)**:
   - Critical government operations: 8-10 points
   - Operational efficiency gains: 6-8 points
   - Cost optimization potential: 5-7 points

4. **Implementation Urgency (15% weight)**:
   - Immediate/emergency needs: 9-10 points
   - Planned upgrades: 6-8 points
   - Future considerations: 3-5 points

TECHNOLOGY CATEGORIES TO PRIORITIZE:
- Infrastructure Technology (servers, networking, datacenters)
- Government System Modernization
- Healthcare IT Systems
- Digital Government Services
- Emergency Response Systems

For valid opportunities, provide:
```json
[
  {
    "bid_number": "auction_identifier",
    "summary": "Brief summary focusing on infrastructure needs",
    "aws_services": ["specific_aws_services"],
    "opportunity_analysis": "Infrastructure modernization assessment",
    "priority_score": number_1_to_10,
    "infrastructure_score": number_1_to_10,
    "aws_fit_score": number_1_to_10,
    "urgency_level": "LOW/MEDIUM/HIGH/CRITICAL",
    "confidence_level": "High/Medium/Low",
    "technology_category": "specific_category"
  }
]
```

Return ONLY the JSON array.
"""

def filter_technology_auctions_enhanced(auctions):
    """Enhanced filtering with infrastructure technology keywords"""
    
    # Enhanced technology keywords
    strong_tech_keywords = [
        'electronic', 'sistema', 'software', 'tecnolog', 'informatic', 'datos',
        'digital', 'computer', 'servidor', 'network', 'database', 'cloud',
        'aplicacion', 'plataforma', 'web', 'internet', 'security', 'seguridad',
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'datacenter', 'centro de datos',
        'storage', 'almacenamiento', 'backup', 'respaldo', 'modernization'
    ]
    
    # Infrastructure specific keywords (higher priority)
    infrastructure_keywords = [
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'datacenter', 'modernizacion',
        'actualizacion', 'reemplazo', 'upgrade', 'migracion'
    ]
    
    filtered_auctions = []
    
    for auction in auctions:
        description = auction.get('description', '').lower()
        bid_number = auction.get('bid_number', '')
        
        if len(description) < 15:
            continue
        
        # Check for infrastructure keywords (higher priority)
        has_infrastructure = any(keyword in description for keyword in infrastructure_keywords)
        has_tech = any(keyword in description for keyword in strong_tech_keywords)
        
        # Exclude obvious physical work
        exclude_keywords = ['pintura', 'plomeria', 'techo', 'piso', 'jardineria']
        has_exclude = any(keyword in description for keyword in exclude_keywords)
        
        if (has_infrastructure or has_tech) and not has_exclude:
            # Add priority flag for infrastructure
            auction['is_infrastructure_priority'] = has_infrastructure
            filtered_auctions.append(auction)
            logger.info(f"Including {bid_number} - {'Infrastructure' if has_infrastructure else 'Technology'}")
    
    return filtered_auctions

def analyze_with_bedrock_enhanced(auction_data):
    """Enhanced analysis with infrastructure focus"""
    
    if not auction_data:
        return []
    
    try:
        bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        batch_size = 10  # Smaller batches for better analysis
        all_opportunities = []
        
        for i in range(0, len(auction_data), batch_size):
            batch = auction_data[i:i + batch_size]
            
            formatted_prompt = ENHANCED_NOVA_PROMPT.format(
                auction_data=json.dumps(batch, ensure_ascii=False, indent=2)
            )
            
            response = bedrock_runtime.invoke_model(
                modelId='amazon.nova-pro-v1:0',
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": formatted_prompt}]}],
                    "inferenceConfig": {
                        "max_new_tokens": 4096,
                        "temperature": 0.2,  # Lower temperature for consistency
                        "top_p": 0.9
                    }
                })
            )
            
            response_body = json.loads(response['body'].read().decode('utf-8'))
            result_text = response_body['output']['message']['content'][0]['text']
            
            try:
                json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
                if json_match:
                    batch_opportunities = json.loads(json_match.group(0))
                    all_opportunities.extend(batch_opportunities)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {e}")
        
        return all_opportunities
        
    except Exception as e:
        logger.error(f"Bedrock analysis error: {e}")
        return []

def save_to_dynamodb_enhanced(opportunities, source_info):
    """Enhanced save with new scoring dimensions"""
    
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(os.environ.get('DYNAMODB_OPPORTUNITIES_TABLE', 'bidwatch_opportunities'))
        
        timestamp = datetime.now().isoformat()
        items_saved = 0
        
        for opportunity in opportunities:
            bid_number = opportunity.get('bid_number', '')
            unique_bid_number = f"OPP-{bid_number}-{int(datetime.now().timestamp() * 1000000)}"
            
            item = {
                'bid_number': unique_bid_number,
                'auction_bid_number': bid_number,
                'auction_title': opportunity.get('summary', ''),
                'opportunity_description': opportunity.get('opportunity_analysis', ''),
                'aws_services': opportunity.get('aws_services', []),
                'opportunity_score': opportunity.get('priority_score', 1),
                'infrastructure_score': opportunity.get('infrastructure_score', 1),
                'aws_fit_score': opportunity.get('aws_fit_score', 1),
                'urgency_level': opportunity.get('urgency_level', 'MEDIUM'),
                'confidence_level': opportunity.get('confidence_level', 'Medium'),
                'technology_category': opportunity.get('technology_category', 'General'),
                'created_at': timestamp,
                'status': 'NEW',
                'source_info': source_info,
                'analysis_version': 'enhanced_infrastructure_v1'
            }
            
            table.put_item(Item=item)
            items_saved += 1
        
        return items_saved
        
    except Exception as e:
        logger.error(f"DynamoDB save error: {e}")
        raise

def lambda_handler(event, context):
    """Enhanced Lambda handler with infrastructure focus"""
    
    try:
        logger.info("Starting enhanced infrastructure analysis...")
        
        # Get auction data (reuse existing function)
        auction_data = get_auction_data_from_dynamodb()
        
        if not auction_data:
            return {
                'statusCode': 200,
                'body': {'message': 'No auctions to analyze', 'opportunities_found': 0}
            }
        
        # Enhanced filtering
        tech_auctions = filter_technology_auctions_enhanced(auction_data)
        
        if not tech_auctions:
            return {
                'statusCode': 200,
                'body': {'message': 'No technology auctions found', 'opportunities_found': 0}
            }
        
        # Enhanced analysis
        opportunities = analyze_with_bedrock_enhanced(tech_auctions)
        
        if not opportunities:
            return {
                'statusCode': 200,
                'body': {'message': 'No opportunities identified', 'opportunities_found': 0}
            }
        
        # Save with enhanced metadata
        source_info = f"Enhanced infrastructure analysis at {datetime.now().isoformat()}"
        items_saved = save_to_dynamodb_enhanced(opportunities, source_info)
        
        return {
            'statusCode': 200,
            'body': {
                'message': 'Enhanced analysis completed',
                'tech_auctions_analyzed': len(tech_auctions),
                'opportunities_found': len(opportunities),
                'items_saved': items_saved,
                'analysis_version': 'enhanced_infrastructure_v1'
            }
        }
        
    except Exception as e:
        logger.error(f"Enhanced lambda error: {str(e)}")
        raise

# Reuse existing helper functions
def get_existing_opportunities():
    """Reuse existing function"""
    pass

def get_auction_data_from_dynamodb():
    """Reuse existing function"""  
    pass
