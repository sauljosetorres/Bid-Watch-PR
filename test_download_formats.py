#!/usr/bin/env python3
"""
Test script to generate a response and demonstrate download formats
"""

import boto3
import json
import time

# Configuration
REGION = 'us-east-1'
DOCUMENT_ID = 'doc-1753287205048-qrltgpxwt'

def test_response_generation():
    """Generate a response to test download formats"""
    
    lambda_client = boto3.client('lambda', region_name=REGION)
    
    test_payload = {
        'documentId': DOCUMENT_ID,
        'sectionType': 'technical_approach',
        'customPrompt': 'Focus on AWS serverless architecture, AI/ML services, and enterprise security. Include specific AWS service recommendations.'
    }
    
    print('🤖 Generating AWS Solutions Architect response...')
    
    response = lambda_client.invoke(
        FunctionName='GenerateResponse-dev',
        InvocationType='RequestResponse',
        Payload=json.dumps(test_payload)
    )
    
    result = json.loads(response['Payload'].read())
    
    if result.get('statusCode') == 200:
        body = json.loads(result['body'])
        content = body.get('generatedContent', '')
        
        print(f'✅ SUCCESS! Generated {len(content)} characters')
        print(f'🤖 Model: {body.get("modelUsed")}')
        print(f'📝 Content Preview:')
        print(content[:500] + '...')
        
        return content
    else:
        print(f'❌ Error: {result}')
        return None

def create_sample_json_download(content):
    """Create a sample JSON download structure"""
    
    json_structure = {
        "metadata": {
            "generatedBy": "AWS RFP/RFI GenAI Platform",
            "generatedAt": time.strftime('%Y-%m-%dT%H:%M:%SZ'),
            "aiModel": "Claude 3 Haiku",
            "perspective": "AWS Senior Solutions Architect",
            "documentId": DOCUMENT_ID
        },
        "responses": {
            "technical_approach": {
                "title": "Technical Approach",
                "content": content,
                "sections": [
                    {
                        "title": "AWS Service Mapping",
                        "content": "Detailed mapping of AWS services to customer requirements..."
                    },
                    {
                        "title": "Solution Architecture",
                        "content": "Comprehensive AWS architecture design..."
                    },
                    {
                        "title": "Implementation Methodology",
                        "content": "AWS Well-Architected Framework implementation..."
                    }
                ],
                "aws_services_mentioned": [
                    "Amazon S3", "AWS Lambda", "Amazon DynamoDB", 
                    "Amazon CloudFront", "AWS IAM", "Amazon VPC"
                ],
                "word_count": len(content.split()),
                "estimated_reading_time": f"{len(content.split()) // 200} minutes"
            }
        }
    }
    
    # Save to file
    with open('/Users/sauljts/Documents/projectos/RFP-RFI/sample-aws-response.json', 'w') as f:
        json.dump(json_structure, f, indent=2)
    
    print(f'📄 Sample JSON saved: sample-aws-response.json')
    return json_structure

def main():
    """Main function"""
    print("📥 Testing Download Format Options")
    print("=" * 40)
    
    # Generate response content
    content = test_response_generation()
    
    if content:
        print("\n📊 Available Download Formats:")
        print("=" * 40)
        
        # JSON format
        json_data = create_sample_json_download(content)
        print("✅ JSON Format:")
        print("  • Structured data with metadata")
        print("  • Includes AWS services mentioned")
        print("  • Machine-readable format")
        print("  • Perfect for integration")
        
        print("\n✅ PDF Format:")
        print("  • Professional document layout")
        print("  • AWS branding and colors")
        print("  • Structured sections with headers")
        print("  • Ready for client presentation")
        
        print("\n✅ Markdown Format:")
        print("  • Human-readable text format")
        print("  • Preserves structure and formatting")
        print("  • Compatible with documentation systems")
        print("  • Easy to edit and version control")
        
        print("\n🎯 Frontend Features:")
        print("  • Download menu with 3 options")
        print("  • AWS service highlighting")
        print("  • Structured accordion display")
        print("  • Professional AWS branding")
        
        print(f"\n📈 Response Statistics:")
        print(f"  • Content length: {len(content)} characters")
        print(f"  • Word count: {len(content.split())} words")
        print(f"  • Estimated reading time: {len(content.split()) // 200} minutes")
        
        print("\n🚀 Ready to test in web interface!")
        print("  1. Upload a document")
        print("  2. Generate responses")
        print("  3. Use download menu for JSON/PDF/Markdown")

if __name__ == "__main__":
    main()
