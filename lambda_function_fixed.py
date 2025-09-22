"""
Fixed BidWatch Analyzer - Handles accented characters properly
"""

import json
import boto3
import logging
import os
import re
import unicodedata
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def normalize_text(text):
    """Remove accents and normalize text for better matching"""
    if not text:
        return ""
    # Convert to lowercase and remove accents
    normalized = unicodedata.normalize('NFD', text.lower())
    return ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')

def filter_technology_auctions_enhanced(auctions):
    """Enhanced filtering with accent-insensitive keyword matching"""
    
    # Enhanced technology keywords (normalized without accents)
    strong_tech_keywords = [
        'electronic', 'sistema', 'software', 'tecnolog', 'informatic', 'datos',
        'digital', 'computer', 'servidor', 'network', 'database', 'cloud',
        'aplicacion', 'plataforma', 'web', 'internet', 'security', 'seguridad',
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'datacenter', 'centro de datos',
        'storage', 'almacenamiento', 'backup', 'respaldo', 'modernization',
        'modernizacion', 'automation', 'automatizacion', 'integration', 'integracion',
        'virtuales', 'virtual', 'laptops', 'alojamiento', 'gestionado'
    ]
    
    # Infrastructure specific keywords (higher priority)
    infrastructure_keywords = [
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'datacenter', 'modernizacion',
        'actualizacion', 'reemplazo', 'upgrade', 'migracion', 'servidor',
        'red', 'conectividad', 'bandwidth', 'ancho de banda', 'virtuales',
        'alojamiento gestionado', 'managed hosting'
    ]
    
    # Medical/healthcare technology
    medical_tech_keywords = [
        'vital records', 'electronic health', 'medical system', 'hospital system',
        'healthcare platform', 'patient data', 'clinical system', 'ehr', 'emr'
    ]
    
    # Exclude obvious physical work
    exclude_keywords = [
        'aire acondicionado', 'hvac', 'construccion', 'pintura', 'plomeria',
        'techo', 'piso', 'ventana', 'puerta', 'baño', 'cocina', 'jardineria'
    ]
    
    filtered_auctions = []
    
    for auction in auctions:
        description = auction.get('description', '')
        bid_number = auction.get('bid_number', '')
        
        # Normalize description for accent-insensitive matching
        normalized_description = normalize_text(description)
        
        if len(normalized_description) < 15 or normalized_description in ['pliego', 'adenda', 'tabla']:
            logger.info(f"Skipping {bid_number} - insufficient description")
            continue
        
        # Check for technology indicators with normalized text
        has_infrastructure = any(normalize_text(keyword) in normalized_description for keyword in infrastructure_keywords)
        has_strong_tech = any(normalize_text(keyword) in normalized_description for keyword in strong_tech_keywords)
        has_medical_tech = any(normalize_text(keyword) in normalized_description for keyword in medical_tech_keywords)
        has_exclude = any(normalize_text(keyword) in normalized_description for keyword in exclude_keywords)
        
        # Include if has technology relevance and not purely physical work
        if (has_infrastructure or has_strong_tech or has_medical_tech):
            if not has_exclude or (has_strong_tech and has_exclude):
                # Add priority flag for infrastructure
                auction['is_infrastructure_priority'] = has_infrastructure
                filtered_auctions.append(auction)
                priority_type = "Infrastructure" if has_infrastructure else "Technology"
                logger.info(f"Including {bid_number} - {priority_type} relevant: {description[:100]}...")
            else:
                logger.info(f"Excluding {bid_number} - physical work detected")
        else:
            logger.info(f"Excluding {bid_number} - not technology related: {description[:50]}...")
    
    logger.info(f"Filtered {len(filtered_auctions)} technology auctions from {len(auctions)} total")
    return filtered_auctions

# Enhanced Nova prompt
ENHANCED_NOVA_PROMPT = """
You are an AWS solutions architect analyzing government procurement opportunities in Puerto Rico.

AUCTION DATA TO ANALYZE:
{auction_data}

SCORING FRAMEWORK (1-10 scale):
1. **Infrastructure Modernization Potential (35% weight)**:
   - Managed hosting/cloud services: 9-10 points
   - Server virtualization: 8-9 points  
   - Network infrastructure: 7-9 points
   - Security services: 7-8 points

2. **AWS Service Alignment (30% weight)**:
   - Perfect AWS fit (EC2, VPC, managed services): 9-10 points
   - Good AWS alignment: 7-8 points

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

# Include all other functions from the original enhanced version
def get_existing_opportunities():
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(os.environ.get('DYNAMODB_OPPORTUNITIES_TABLE', 'bidwatch_opportunities'))
        
        response = table.scan(ProjectionExpression='auction_bid_number')
        existing_bid_numbers = set()
        
        for item in response['Items']:
            if 'auction_bid_number' in item:
                existing_bid_numbers.add(item['auction_bid_number'])
        
        while 'LastEvaluatedKey' in response:
            response = table.scan(
                ProjectionExpression='auction_bid_number',
                ExclusiveStartKey=response['LastEvaluatedKey']
            )
            for item in response['Items']:
                if 'auction_bid_number' in item:
                    existing_bid_numbers.add(item['auction_bid_number'])
        
        return existing_bid_numbers
        
    except Exception as e:
        logger.error(f"Error getting existing opportunities: {e}")
        return set()

def get_auction_data_from_dynamodb():
    try:
        dynamodb = boto3.resource('dynamodb')
        auctions_table = dynamodb.Table(os.environ.get('DYNAMODB_AUCTIONS_TABLE', 'bidwatch_auction_data'))
        
        existing_opportunities = get_existing_opportunities()
        
        response = auctions_table.scan()
        auction_items = response['Items']
        
        while 'LastEvaluatedKey' in response:
            response = auctions_table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            auction_items.extend(response['Items'])
        
        new_auctions = []
        for auction in auction_items:
            bid_number = auction.get('bid_number', '')
            if bid_number and bid_number not in existing_opportunities:
                new_auctions.append(auction)
        
        logger.info(f"Found {len(auction_items)} total auctions, {len(new_auctions)} new auctions")
        
        tech_relevant_auctions = filter_technology_auctions_enhanced(new_auctions)
        return tech_relevant_auctions
        
    except Exception as e:
        logger.error(f"Error getting auction data: {e}")
        raise

def analyze_with_bedrock_enhanced(auction_data):
    if not auction_data:
        return []
    
    try:
        bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        formatted_prompt = ENHANCED_NOVA_PROMPT.format(
            auction_data=json.dumps(auction_data, ensure_ascii=False, indent=2)
        )
        
        response = bedrock_runtime.invoke_model(
            modelId='amazon.nova-pro-v1:0',
            body=json.dumps({
                "messages": [{"role": "user", "content": [{"text": formatted_prompt}]}],
                "inferenceConfig": {
                    "max_new_tokens": 4096,
                    "temperature": 0.2,
                    "top_p": 0.9
                }
            })
        )
        
        response_body = json.loads(response['body'].read().decode('utf-8'))
        result_text = response_body['output']['message']['content'][0]['text']
        
        try:
            json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
            if json_match:
                opportunities = json.loads(json_match.group(0))
                logger.info(f"Parsed {len(opportunities)} opportunities")
                return opportunities
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
        
        return []
        
    except Exception as e:
        logger.error(f"Bedrock analysis error: {e}")
        return []

def save_to_dynamodb_enhanced(opportunities, source_info):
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
                'analysis_version': 'fixed_accent_v1'
            }
            
            table.put_item(Item=item)
            items_saved += 1
            logger.info(f"Saved opportunity for auction {bid_number}")
        
        return items_saved
        
    except Exception as e:
        logger.error(f"DynamoDB save error: {e}")
        raise

def lambda_handler(event, context):
    try:
        logger.info("Starting FIXED accent-insensitive analysis...")
        
        auction_data = get_auction_data_from_dynamodb()
        
        if not auction_data:
            return {
                'statusCode': 200,
                'body': {'message': 'No technology-relevant auctions found', 'opportunities_found': 0}
            }
        
        opportunities = analyze_with_bedrock_enhanced(auction_data)
        
        if not opportunities:
            return {
                'statusCode': 200,
                'body': {
                    'message': 'Analysis completed - no opportunities identified',
                    'tech_auctions_analyzed': len(auction_data),
                    'opportunities_found': 0
                }
            }
        
        source_info = f"Fixed accent-insensitive analysis at {datetime.now().isoformat()}"
        items_saved = save_to_dynamodb_enhanced(opportunities, source_info)
        
        return {
            'statusCode': 200,
            'body': {
                'message': 'FIXED analysis completed successfully',
                'tech_auctions_analyzed': len(auction_data),
                'opportunities_found': len(opportunities),
                'items_saved': items_saved,
                'analysis_version': 'fixed_accent_v1'
            }
        }
        
    except Exception as e:
        logger.error(f"Fixed lambda error: {str(e)}")
        raise
