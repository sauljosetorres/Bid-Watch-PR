"""
COMPLETE Fixed BidWatch Analyzer - Robust JSON parsing and full analysis
"""

import json
import boto3
import logging
import os
import re
import unicodedata
from datetime import datetime
from decimal import Decimal

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def normalize_text(text):
    if not text:
        return ""
    normalized = unicodedata.normalize('NFD', text.lower())
    return ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')

def filter_technology_auctions_enhanced(auctions):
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
    
    infrastructure_keywords = [
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'datacenter', 'modernizacion',
        'actualizacion', 'reemplazo', 'upgrade', 'migracion', 'servidor',
        'red', 'conectividad', 'bandwidth', 'ancho de banda', 'virtuales',
        'alojamiento gestionado', 'managed hosting'
    ]
    
    exclude_keywords = [
        'aire acondicionado', 'hvac', 'construccion', 'pintura', 'plomeria',
        'techo', 'piso', 'ventana', 'puerta', 'baño', 'cocina', 'jardineria'
    ]
    
    filtered_auctions = []
    
    for auction in auctions:
        description = auction.get('description', '')
        bid_number = auction.get('bid_number', '')
        
        normalized_description = normalize_text(description)
        
        if len(normalized_description) < 15:
            continue
        
        has_infrastructure = any(normalize_text(keyword) in normalized_description for keyword in infrastructure_keywords)
        has_strong_tech = any(normalize_text(keyword) in normalized_description for keyword in strong_tech_keywords)
        has_exclude = any(normalize_text(keyword) in normalized_description for keyword in exclude_keywords)
        
        if (has_infrastructure or has_strong_tech) and not has_exclude:
            auction['is_infrastructure_priority'] = has_infrastructure
            filtered_auctions.append(auction)
            priority_type = "Infrastructure" if has_infrastructure else "Technology"
            logger.info(f"Including {bid_number} - {priority_type}: {description[:80]}...")
    
    logger.info(f"Filtered {len(filtered_auctions)} technology auctions from {len(auctions)} total")
    return filtered_auctions

# Simplified Nova prompt for better JSON parsing
SIMPLE_NOVA_PROMPT = """
Analyze these Puerto Rico government auctions for AWS opportunities:

{auction_data}

For each genuine technology opportunity, return ONLY this JSON format:

[
  {{
    "bid_number": "25J-24951",
    "summary": "Managed hosting and security services for government technology infrastructure",
    "aws_services": ["Amazon EC2", "AWS VPC", "AWS Security Hub", "AWS Systems Manager"],
    "opportunity_analysis": "Department needs managed hosting for virtual servers and networking equipment. Perfect fit for AWS managed services.",
    "priority_score": 9,
    "infrastructure_score": 9,
    "aws_fit_score": 8,
    "urgency_level": "HIGH",
    "confidence_level": "High",
    "technology_category": "Infrastructure Technology"
  }}
]

Return ONLY the JSON array, no other text.
"""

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

def analyze_with_bedrock_robust(auction_data):
    if not auction_data:
        return []
    
    try:
        bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        # Process smaller batches for better parsing
        batch_size = 5
        all_opportunities = []
        
        for i in range(0, len(auction_data), batch_size):
            batch = auction_data[i:i + batch_size]
            
            formatted_prompt = SIMPLE_NOVA_PROMPT.format(
                auction_data=json.dumps(batch, ensure_ascii=False, indent=2, cls=DecimalEncoder)
            )
            
            logger.info(f"Analyzing batch {i//batch_size + 1} with {len(batch)} auctions")
            
            response = bedrock_runtime.invoke_model(
                modelId='amazon.nova-pro-v1:0',
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": formatted_prompt}]}],
                    "inferenceConfig": {
                        "max_new_tokens": 2048,
                        "temperature": 0.1,  # Very low temperature for consistent JSON
                        "top_p": 0.9
                    }
                })
            )
            
            response_body = json.loads(response['body'].read().decode('utf-8'))
            result_text = response_body['output']['message']['content'][0]['text']
            
            logger.info(f"Nova response: {result_text[:200]}...")
            
            # Multiple JSON parsing strategies
            opportunities = []
            
            # Strategy 1: Direct JSON parsing
            try:
                if result_text.strip().startswith('['):
                    opportunities = json.loads(result_text.strip())
                    logger.info(f"Direct JSON parsing successful: {len(opportunities)} opportunities")
                else:
                    raise ValueError("Not a JSON array")
            except:
                # Strategy 2: Extract JSON array with regex
                try:
                    json_match = re.search(r'\[.*?\]', result_text, re.DOTALL)
                    if json_match:
                        opportunities = json.loads(json_match.group(0))
                        logger.info(f"Regex JSON parsing successful: {len(opportunities)} opportunities")
                    else:
                        raise ValueError("No JSON array found")
                except:
                    # Strategy 3: Clean and parse
                    try:
                        # Remove markdown formatting and extra text
                        cleaned = re.sub(r'```json\s*', '', result_text)
                        cleaned = re.sub(r'```\s*', '', cleaned)
                        cleaned = cleaned.strip()
                        
                        if cleaned.startswith('[') and cleaned.endswith(']'):
                            opportunities = json.loads(cleaned)
                            logger.info(f"Cleaned JSON parsing successful: {len(opportunities)} opportunities")
                        else:
                            logger.warning(f"Could not parse JSON from: {result_text[:100]}...")
                    except Exception as e:
                        logger.error(f"All JSON parsing strategies failed: {e}")
                        logger.error(f"Raw response: {result_text}")
            
            if opportunities:
                all_opportunities.extend(opportunities)
                logger.info(f"Added {len(opportunities)} opportunities from batch")
        
        logger.info(f"Total opportunities found: {len(all_opportunities)}")
        return all_opportunities
        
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
                'analysis_version': 'complete_robust_v1'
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
        logger.info("Starting COMPLETE ROBUST analysis...")
        
        auction_data = get_auction_data_from_dynamodb()
        
        if not auction_data:
            return {
                'statusCode': 200,
                'body': {'message': 'No technology-relevant auctions found', 'opportunities_found': 0}
            }
        
        logger.info(f"Analyzing {len(auction_data)} technology auctions with robust parsing")
        opportunities = analyze_with_bedrock_robust(auction_data)
        
        if not opportunities:
            return {
                'statusCode': 200,
                'body': {
                    'message': 'Analysis completed - no opportunities identified',
                    'tech_auctions_analyzed': len(auction_data),
                    'opportunities_found': 0
                }
            }
        
        source_info = f"Complete robust analysis at {datetime.now().isoformat()}"
        items_saved = save_to_dynamodb_enhanced(opportunities, source_info)
        
        return {
            'statusCode': 200,
            'body': {
                'message': 'COMPLETE ROBUST analysis completed successfully',
                'tech_auctions_analyzed': len(auction_data),
                'opportunities_found': len(opportunities),
                'items_saved': items_saved,
                'analysis_version': 'complete_robust_v1'
            }
        }
        
    except Exception as e:
        logger.error(f"Complete robust lambda error: {str(e)}")
        raise
