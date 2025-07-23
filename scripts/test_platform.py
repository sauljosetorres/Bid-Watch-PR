#!/usr/bin/env python3
"""
Test script for RFP/RFI GenAI Platform
Tests the deployed Lambda functions and Step Functions
"""

import boto3
import json
import time
import uuid
from datetime import datetime

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'

# Initialize AWS clients
lambda_client = boto3.client('lambda', region_name=REGION)
stepfunctions_client = boto3.client('stepfunctions', region_name=REGION)
s3_client = boto3.client('s3', region_name=REGION)
dynamodb = boto3.resource('dynamodb', region_name=REGION)

def test_document_processing():
    """Test the document processing Lambda function"""
    print("🧪 Testing Document Processing Function...")
    
    function_name = f'ProcessRFPDocument-{ENVIRONMENT}'
    
    # Create a mock S3 event
    test_event = {
        'Records': [{
            's3': {
                'bucket': {'name': f'rfp-rfi-documents-{ENVIRONMENT}-{ACCOUNT_ID}'},
                'object': {'key': 'test-document.pdf'}
            }
        }]
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(test_event)
        )
        
        result = json.loads(response['Payload'].read())
        print(f"✅ Function executed successfully")
        print(f"📄 Response: {json.dumps(result, indent=2)}")
        
        return result.get('documentId') if 'documentId' in str(result) else None
        
    except Exception as e:
        print(f"❌ Error testing document processing: {e}")
        return None

def test_response_generation(document_id=None):
    """Test the response generation Lambda function"""
    print("\n🧪 Testing Response Generation Function...")
    
    function_name = f'GenerateResponse-{ENVIRONMENT}'
    
    # Use test document ID or create a mock one
    test_document_id = document_id or str(uuid.uuid4())
    
    test_event = {
        'documentId': test_document_id,
        'sectionType': 'technical_approach',
        'customPrompt': 'Focus on cloud-native solutions and AWS services'
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(test_event)
        )
        
        result = json.loads(response['Payload'].read())
        print(f"✅ Function executed successfully")
        print(f"📝 Response: {json.dumps(result, indent=2)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing response generation: {e}")
        return False

def test_step_functions():
    """Test the Step Functions state machine"""
    print("\n🧪 Testing Step Functions Workflow...")
    
    state_machine_arn = f'arn:aws:states:{REGION}:{ACCOUNT_ID}:stateMachine:RFPProcessing-{ENVIRONMENT}'
    
    # Create test input
    test_input = {
        'documentId': str(uuid.uuid4()),
        'bucket': f'rfp-rfi-documents-{ENVIRONMENT}-{ACCOUNT_ID}',
        'key': 'test-workflow-document.pdf'
    }
    
    try:
        response = stepfunctions_client.start_execution(
            stateMachineArn=state_machine_arn,
            name=f'test-execution-{int(time.time())}',
            input=json.dumps(test_input)
        )
        
        execution_arn = response['executionArn']
        print(f"✅ Workflow started successfully")
        print(f"🔄 Execution ARN: {execution_arn}")
        
        # Wait a bit and check status
        time.sleep(5)
        
        status_response = stepfunctions_client.describe_execution(
            executionArn=execution_arn
        )
        
        print(f"📊 Execution Status: {status_response['status']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Step Functions: {e}")
        return False

def check_resources():
    """Check if all required AWS resources exist"""
    print("🔍 Checking AWS Resources...")
    
    resources_status = {}
    
    # Check Lambda functions
    functions = [f'ProcessRFPDocument-{ENVIRONMENT}', f'GenerateResponse-{ENVIRONMENT}']
    
    for function_name in functions:
        try:
            lambda_client.get_function(FunctionName=function_name)
            resources_status[f'Lambda: {function_name}'] = '✅ Exists'
        except Exception:
            resources_status[f'Lambda: {function_name}'] = '❌ Missing'
    
    # Check S3 buckets
    buckets = [
        f'rfp-rfi-documents-{ENVIRONMENT}-{ACCOUNT_ID}',
        f'rfp-rfi-knowledge-{ENVIRONMENT}-{ACCOUNT_ID}',
        f'rfp-rfi-responses-{ENVIRONMENT}-{ACCOUNT_ID}'
    ]
    
    for bucket_name in buckets:
        try:
            s3_client.head_bucket(Bucket=bucket_name)
            resources_status[f'S3: {bucket_name}'] = '✅ Exists'
        except Exception:
            resources_status[f'S3: {bucket_name}'] = '❌ Missing'
    
    # Check DynamoDB table
    table_name = f'RFP-Metadata-{ENVIRONMENT}'
    try:
        table = dynamodb.Table(table_name)
        table.load()
        resources_status[f'DynamoDB: {table_name}'] = '✅ Exists'
    except Exception:
        resources_status[f'DynamoDB: {table_name}'] = '❌ Missing'
    
    # Check Step Functions
    state_machine_arn = f'arn:aws:states:{REGION}:{ACCOUNT_ID}:stateMachine:RFPProcessing-{ENVIRONMENT}'
    try:
        stepfunctions_client.describe_state_machine(stateMachineArn=state_machine_arn)
        resources_status[f'Step Functions: RFPProcessing-{ENVIRONMENT}'] = '✅ Exists'
    except Exception:
        resources_status[f'Step Functions: RFPProcessing-{ENVIRONMENT}'] = '❌ Missing'
    
    # Print results
    print("\n📋 Resource Status:")
    for resource, status in resources_status.items():
        print(f"  {resource}: {status}")
    
    return all('✅' in status for status in resources_status.values())

def main():
    """Main test function"""
    print("🚀 RFP/RFI GenAI Platform Test Suite")
    print("=" * 50)
    
    # Check resources first
    if not check_resources():
        print("\n❌ Some resources are missing. Please check your deployment.")
        return
    
    print("\n✅ All resources are available. Starting functional tests...\n")
    
    # Test individual functions
    document_id = test_document_processing()
    test_response_generation(document_id)
    test_step_functions()
    
    print("\n" + "=" * 50)
    print("🎉 Test Suite Completed!")
    print("\n💡 Next Steps:")
    print("  1. Deploy API Gateway for web interface")
    print("  2. Test with real RFP documents")
    print("  3. Set up monitoring and alerts")
    print("  4. Configure custom domain")

if __name__ == "__main__":
    main()
