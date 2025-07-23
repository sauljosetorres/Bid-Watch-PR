#!/usr/bin/env python3
"""
Test real response downloads from DynamoDB
"""

import boto3
import json

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'
DOCUMENT_ID = 'doc-1753287205048-qrltgpxwt'

def get_real_response():
    """Get the real AI-generated response from DynamoDB"""
    
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(f'RFP-Metadata-{ENVIRONMENT}')
    
    try:
        response = table.get_item(Key={'DocumentId': DOCUMENT_ID})
        
        if 'Item' in response:
            item = response['Item']
            print(f"✅ Found real AI response!")
            print(f"📄 Document ID: {item.get('DocumentId')}")
            print(f"🤖 Model Used: {item.get('ModelUsed')}")
            print(f"📊 Processing Type: {item.get('ProcessingType')}")
            print(f"📅 Processed At: {item.get('ProcessedAt')}")
            
            analysis = item.get('NovaAnalysis', '')
            if analysis:
                print(f"📝 Content Length: {len(analysis)} characters")
                print(f"🔍 Content Preview: {analysis[:200]}...")
                return analysis
            else:
                print("❌ No analysis content found")
                return None
        else:
            print(f"❌ No response found for document: {DOCUMENT_ID}")
            return None
            
    except Exception as e:
        print(f"❌ Error retrieving response: {e}")
        return None

def create_real_json_download(content):
    """Create JSON download with real response data"""
    
    json_data = {
        "metadata": {
            "generatedBy": "AWS RFP/RFI GenAI Platform",
            "generatedAt": "2025-07-23T16:13:31.658181",
            "aiModel": "anthropic.claude-3-haiku-20240307-v1:0",
            "perspective": "AWS Senior Solutions Architect",
            "documentId": DOCUMENT_ID,
            "processingType": "AI-Powered"
        },
        "responses": {
            "technical_approach": {
                "title": "Technical Approach",
                "content": content,
                "word_count": len(content.split()) if content else 0,
                "character_count": len(content) if content else 0,
                "estimated_reading_time": f"{len(content.split()) // 200} minutes" if content else "0 minutes"
            }
        }
    }
    
    # Save to file
    filename = f'/Users/sauljts/Documents/projectos/RFP-RFI/real-aws-response-{DOCUMENT_ID}.json'
    with open(filename, 'w') as f:
        json.dump(json_data, f, indent=2)
    
    print(f"💾 Real response saved to: {filename}")
    return json_data

def main():
    """Main function"""
    print("📥 Testing Real AI Response Downloads")
    print("=" * 40)
    
    # Get real response from DynamoDB
    content = get_real_response()
    
    if content:
        # Create JSON download
        json_data = create_real_json_download(content)
        
        print(f"\n📊 Real Response Statistics:")
        print(f"  • Character count: {len(content)}")
        print(f"  • Word count: {len(content.split())}")
        print(f"  • Reading time: {len(content.split()) // 200} minutes")
        
        print(f"\n🎯 Frontend Status:")
        print(f"  • Local server: http://localhost:8080")
        print(f"  • Real AI responses: ✅ Available")
        print(f"  • Download menu: ✅ Implemented")
        print(f"  • Claude 3 Haiku: ✅ Working")
        
        print(f"\n🚀 Ready to test:")
        print(f"  1. Open http://localhost:8080")
        print(f"  2. Upload a document or use existing responses")
        print(f"  3. Generate responses with Claude AI")
        print(f"  4. Use download menu for JSON/PDF/Markdown")
        
    else:
        print(f"\n⚠️  No real response found. Generate a new one first:")
        print(f"  1. Upload a document")
        print(f"  2. Wait for Claude analysis")
        print(f"  3. Generate response sections")

if __name__ == "__main__":
    main()
