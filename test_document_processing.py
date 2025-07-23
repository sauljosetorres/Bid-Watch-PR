#!/usr/bin/env python3
"""
Test document processing for the specific document ID
"""

import boto3
import json

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'
DOCUMENT_ID = 'doc-1753285928801-drayu7llb'

# Initialize AWS clients
lambda_client = boto3.client('lambda', region_name=REGION)
dynamodb = boto3.resource('dynamodb', region_name=REGION)

def trigger_processing():
    """Trigger processing for the specific document"""
    
    function_name = f'ProcessRFPDocument-{ENVIRONMENT}'
    
    # Create S3 event for the document
    s3_event = {
        'Records': [{
            's3': {
                'bucket': {'name': f'rfp-rfi-documents-{ENVIRONMENT}-530588481136'},
                'object': {'key': f'uploads/{DOCUMENT_ID}.pdf'}
            }
        }]
    }
    
    try:
        # Invoke the Lambda function
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',  # Synchronous for testing
            Payload=json.dumps(s3_event)
        )
        
        # Parse response
        result = json.loads(response['Payload'].read())
        
        print(f"✅ Lambda function executed successfully")
        print(f"📄 Response: {json.dumps(result, indent=2)}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error invoking Lambda function: {e}")
        return None

def check_dynamodb_status():
    """Check the document status in DynamoDB"""
    
    table_name = f'RFP-Metadata-{ENVIRONMENT}'
    table = dynamodb.Table(table_name)
    
    try:
        response = table.get_item(
            Key={'DocumentId': DOCUMENT_ID}
        )
        
        if 'Item' in response:
            item = response['Item']
            print(f"\\n📊 DynamoDB Status:")
            print(f"Document ID: {item.get('DocumentId')}")
            print(f"Status: {item.get('Status')}")
            print(f"Processed At: {item.get('ProcessedAt')}")
            print(f"Model Used: {item.get('ModelUsed')}")
            print(f"File Size: {item.get('DocumentSize')} bytes")
            
            if 'NovaAnalysis' in item:
                analysis = json.loads(item['NovaAnalysis'])
                print(f"\\n🔍 Analysis Summary:")
                print(f"Document Type: {analysis.get('document_type')}")
                print(f"Deadline: {analysis.get('submission_deadline')}")
                print(f"Key Requirements: {len(analysis.get('key_requirements', []))} items")
                print(f"Evaluation Criteria: {len(analysis.get('evaluation_criteria', []))} items")
            
            return item
        else:
            print(f"❌ No DynamoDB entry found for document: {DOCUMENT_ID}")
            return None
            
    except Exception as e:
        print(f"❌ Error checking DynamoDB: {e}")
        return None

def main():
    """Main function"""
    print(f"🧪 Testing Document Processing for: {DOCUMENT_ID}")
    print("=" * 60)
    
    # Trigger processing
    print("\\n🚀 Triggering Lambda function...")
    result = trigger_processing()
    
    if result and result.get('statusCode') == 200:
        print("\\n⏳ Waiting for processing to complete...")
        import time
        time.sleep(2)
        
        # Check DynamoDB status
        print("\\n🔍 Checking DynamoDB status...")
        db_item = check_dynamodb_status()
        
        if db_item and db_item.get('Status') == 'ANALYZED':
            print("\\n🎉 Document processing completed successfully!")
            print("\\n💡 Next steps:")
            print("  1. Test response generation with Claude")
            print("  2. Try the web interface again")
            print("  3. Enable Bedrock models for AI analysis")
        else:
            print("\\n⚠️  Processing may still be in progress or failed")
    else:
        print("\\n❌ Lambda function execution failed")

if __name__ == "__main__":
    main()
