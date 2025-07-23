#!/usr/bin/env python3
"""
Test real Claude AI processing by uploading a new document
"""

import boto3
import json
import time

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'

def create_test_document():
    """Create a realistic RFP test document"""
    
    rfp_content = """REQUEST FOR PROPOSAL (RFP)
RFP Number: RFP-2025-AI-001
Issue Date: January 15, 2025
Submission Deadline: February 28, 2025

ARTIFICIAL INTELLIGENCE DOCUMENT PROCESSING PLATFORM

1. PROJECT OVERVIEW
The Department of Technology Services seeks a comprehensive AI-powered document processing platform capable of analyzing, extracting, and generating responses to Request for Proposal (RFP) and Request for Information (RFI) documents.

2. SCOPE OF WORK
The contractor shall provide:
- AI-powered document analysis using advanced OCR and NLP
- Automated requirement extraction and categorization
- Intelligent response generation capabilities
- Cloud-based deployment with high availability
- Integration with existing procurement systems
- Comprehensive security and compliance framework

3. TECHNICAL REQUIREMENTS
- Support for PDF, Word, and text document formats
- Real-time processing capabilities (< 5 minutes per document)
- RESTful API for system integration
- Multi-tenant architecture supporting 500+ concurrent users
- 99.9% uptime SLA requirement
- Data encryption at rest and in transit
- GDPR and SOC 2 Type II compliance

4. FUNCTIONAL REQUIREMENTS
- Document upload and management interface
- Automated requirement extraction and analysis
- Response template generation and customization
- Collaborative editing and review workflows
- Audit trail and version control
- Reporting and analytics dashboard

5. EVALUATION CRITERIA
Proposals will be evaluated based on:
- Technical Approach and Innovation (40%)
- Past Performance and Experience (25%)
- Cost and Value Proposition (20%)
- Implementation Timeline and Approach (15%)

6. SUBMISSION REQUIREMENTS
Vendors must provide:
- Technical proposal detailing solution architecture
- Past performance examples with similar projects
- Detailed cost breakdown and pricing model
- Implementation timeline and project plan
- Security and compliance documentation
- References from at least 3 similar projects

7. CONTRACT INFORMATION
- Contract Type: Firm Fixed Price
- Contract Duration: 3 years with 2 one-year options
- Estimated Value: $1.2M - $3.5M
- Performance Period: 6 months implementation + 3 years operation

8. CONTACT INFORMATION
Contracting Officer: Sarah Johnson
Email: procurement@techservices.gov
Technical Point of Contact: Dr. Michael Chen
Email: technical.lead@techservices.gov

9. SUBMISSION INSTRUCTIONS
Submit proposals electronically to: rfp-submissions@techservices.gov
Deadline: February 28, 2025, 5:00 PM EST
Late submissions will not be accepted.

10. TERMS AND CONDITIONS
- All submissions become property of the Department
- The Department reserves the right to reject any or all proposals
- Vendors are responsible for all costs associated with proposal preparation
- Award notification will be made within 30 days of submission deadline
"""
    
    return rfp_content

def upload_test_document():
    """Upload a test RFP document to S3"""
    
    s3 = boto3.client('s3', region_name=REGION)
    bucket_name = f'rfp-rfi-documents-{ENVIRONMENT}-530588481136'
    
    # Create new document ID
    import uuid
    document_id = f"doc-{int(time.time())}-{str(uuid.uuid4())[:8]}"
    key = f"uploads/{document_id}.txt"
    
    # Upload the test document
    rfp_content = create_test_document()
    
    try:
        s3.put_object(
            Bucket=bucket_name,
            Key=key,
            Body=rfp_content.encode('utf-8'),
            ContentType='text/plain',
            Metadata={
                'original-name': 'RFP-2025-AI-001.txt',
                'uploaded-at': time.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'document-id': document_id,
                'test-document': 'true'
            }
        )
        
        print(f"✅ Uploaded test RFP document: {document_id}")
        print(f"📄 S3 Location: s3://{bucket_name}/{key}")
        return document_id, key
        
    except Exception as e:
        print(f"❌ Error uploading document: {e}")
        return None, None

def trigger_claude_processing(document_id, key):
    """Trigger processing with Claude AI"""
    
    lambda_client = boto3.client('lambda', region_name=REGION)
    function_name = f'ProcessRFPDocument-{ENVIRONMENT}'
    
    # Create S3 event
    s3_event = {
        'Records': [{
            's3': {
                'bucket': {'name': f'rfp-rfi-documents-{ENVIRONMENT}-530588481136'},
                'object': {'key': key}
            }
        }]
    }
    
    try:
        print(f"🤖 Triggering Claude AI processing...")
        
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(s3_event)
        )
        
        result = json.loads(response['Payload'].read())
        print(f"✅ Claude processing completed!")
        print(f"📄 Response: {json.dumps(result, indent=2)}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error triggering processing: {e}")
        return None

def check_claude_results(document_id):
    """Check the results of Claude processing"""
    
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(f'RFP-Metadata-{ENVIRONMENT}')
    
    try:
        response = table.get_item(Key={'DocumentId': document_id})
        
        if 'Item' in response:
            item = response['Item']
            print(f"\\n📊 Claude AI Analysis Results:")
            print(f"Document ID: {item.get('DocumentId')}")
            print(f"Status: {item.get('Status')}")
            print(f"Model Used: {item.get('ModelUsed')}")
            print(f"Processing Type: {item.get('ProcessingType')}")
            print(f"Processed At: {item.get('ProcessedAt')}")
            
            if 'NovaAnalysis' in item:
                try:
                    analysis = json.loads(item['NovaAnalysis'])
                    print(f"\\n🔍 Claude Extracted Information:")
                    print(f"Document Type: {analysis.get('document_type')}")
                    print(f"Submission Deadline: {analysis.get('submission_deadline')}")
                    print(f"Estimated Value: {analysis.get('estimated_value')}")
                    print(f"Key Requirements ({len(analysis.get('key_requirements', []))} items):")
                    for i, req in enumerate(analysis.get('key_requirements', [])[:3], 1):
                        print(f"  {i}. {req}")
                    print(f"Evaluation Criteria ({len(analysis.get('evaluation_criteria', []))} items):")
                    for i, criteria in enumerate(analysis.get('evaluation_criteria', [])[:3], 1):
                        print(f"  {i}. {criteria}")
                    
                    if analysis.get('summary'):
                        print(f"\\n📝 Summary: {analysis.get('summary')}")
                        
                except json.JSONDecodeError:
                    print(f"\\n📄 Raw Analysis: {item['NovaAnalysis'][:500]}...")
            
            return item
        else:
            print(f"❌ No results found for document: {document_id}")
            return None
            
    except Exception as e:
        print(f"❌ Error checking results: {e}")
        return None

def main():
    """Main function to test real Claude AI"""
    print("🤖 Testing Real Claude AI Processing")
    print("=" * 40)
    
    # Upload test document
    print("\\n📤 Creating and uploading realistic RFP document...")
    document_id, key = upload_test_document()
    
    if not document_id:
        print("❌ Failed to upload test document")
        return
    
    # Trigger Claude processing
    print(f"\\n🧠 Processing with Claude AI...")
    result = trigger_claude_processing(document_id, key)
    
    if not result or result.get('statusCode') != 200:
        print("❌ Processing failed")
        return
    
    # Wait for processing to complete
    print("\\n⏳ Waiting for Claude analysis to complete...")
    time.sleep(5)
    
    # Check results
    print("\\n🔍 Checking Claude AI results...")
    analysis_result = check_claude_results(document_id)
    
    if analysis_result:
        model_used = analysis_result.get('ModelUsed', 'unknown')
        if 'claude' in model_used:
            print("\\n🎉 SUCCESS: Real Claude AI processing is working!")
            print(f"✅ Used model: {model_used}")
            print(f"✅ Processing type: {analysis_result.get('ProcessingType')}")
        else:
            print(f"\\n⚠️  Used fallback model: {model_used}")
            print("Claude AI may need additional configuration")
    
    print("\\n" + "=" * 40)
    print("🚀 Claude AI Test Complete!")
    print(f"\\n📋 Test Document ID: {document_id}")
    print("\\n💡 Next steps:")
    print("  1. Test response generation with Claude")
    print("  2. Try the web interface with this document")
    print("  3. Upload more complex documents for testing")

if __name__ == "__main__":
    main()
