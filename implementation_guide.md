# RFP/RFI Platform Implementation Guide

## Quick Start Implementation

### Prerequisites
- AWS Account with appropriate permissions
- AWS CLI configured
- Python 3.9+ environment
- Node.js for frontend development

### Step 1: Core AWS Services Setup

#### 1.1 Enable Amazon Bedrock Models
```bash
# Enable Claude 4 and Nova models in your AWS region
aws bedrock put-model-invocation-logging-configuration \
    --region us-east-1 \
    --logging-config '{
        "cloudWatchConfig": {
            "logGroupName": "/aws/bedrock/modelinvocations",
            "roleArn": "arn:aws:iam::ACCOUNT:role/BedrockLoggingRole"
        }
    }'
```

#### 1.2 Create S3 Buckets
```bash
# Document storage bucket
aws s3 mb s3://rfp-rfi-documents-$(date +%s)

# Knowledge base bucket
aws s3 mb s3://rfp-rfi-knowledge-base-$(date +%s)

# Generated responses bucket
aws s3 mb s3://rfp-rfi-responses-$(date +%s)
```

#### 1.3 DynamoDB Tables
```bash
# Metadata and tracking table
aws dynamodb create-table \
    --table-name RFP-Metadata \
    --attribute-definitions \
        AttributeName=DocumentId,AttributeType=S \
        AttributeName=CreatedDate,AttributeType=S \
    --key-schema \
        AttributeName=DocumentId,KeyType=HASH \
        AttributeName=CreatedDate,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST
```

### Step 2: Lambda Functions

#### 2.1 Document Processing Function
```python
import json
import boto3
import uuid
from datetime import datetime

def lambda_handler(event, context):
    """
    Process uploaded RFP/RFI documents using Amazon Nova
    """
    
    # Initialize AWS clients
    bedrock = boto3.client('bedrock-runtime')
    s3 = boto3.client('s3')
    dynamodb = boto3.resource('dynamodb')
    
    # Extract document from S3
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    # Process with Amazon Nova
    response = bedrock.invoke_model(
        modelId='amazon.nova-pro-v1:0',
        body=json.dumps({
            "inputText": f"Analyze this RFP document and extract: 1) Key requirements, 2) Submission deadline, 3) Evaluation criteria, 4) Technical specifications. Document: s3://{bucket}/{key}",
            "textGenerationConfig": {
                "maxTokenCount": 4000,
                "temperature": 0.1
            }
        })
    )
    
    # Parse Nova response
    nova_result = json.loads(response['body'].read())
    
    # Store metadata in DynamoDB
    table = dynamodb.Table('RFP-Metadata')
    document_id = str(uuid.uuid4())
    
    table.put_item(
        Item={
            'DocumentId': document_id,
            'CreatedDate': datetime.now().isoformat(),
            'S3Bucket': bucket,
            'S3Key': key,
            'NovaAnalysis': nova_result['results'][0]['outputText'],
            'Status': 'ANALYZED'
        }
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'documentId': document_id,
            'analysis': nova_result['results'][0]['outputText']
        })
    }
```

#### 2.2 Response Generation Function
```python
import json
import boto3

def lambda_handler(event, context):
    """
    Generate RFP responses using Claude 4
    """
    
    bedrock = boto3.client('bedrock-runtime')
    dynamodb = boto3.resource('dynamodb')
    
    document_id = event['documentId']
    section_type = event['sectionType']  # e.g., 'technical_approach', 'past_performance'
    
    # Retrieve document analysis from DynamoDB
    table = dynamodb.Table('RFP-Metadata')
    response = table.get_item(Key={'DocumentId': document_id})
    
    if 'Item' not in response:
        return {'statusCode': 404, 'body': 'Document not found'}
    
    nova_analysis = response['Item']['NovaAnalysis']
    
    # Generate response with Claude 4
    claude_response = bedrock.invoke_model(
        modelId='anthropic.claude-3-5-sonnet-20241022-v2:0',
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "messages": [
                {
                    "role": "user",
                    "content": f"""
                    Based on this RFP analysis: {nova_analysis}
                    
                    Generate a professional {section_type} section for our proposal response.
                    
                    Requirements:
                    - Address all requirements mentioned in the analysis
                    - Use professional, persuasive language
                    - Include specific examples and methodologies
                    - Ensure compliance with stated evaluation criteria
                    - Format for easy reading with clear headings
                    
                    Company Context: We are a technology consulting firm with expertise in cloud solutions, AI/ML, and digital transformation.
                    """
                }
            ]
        })
    )
    
    claude_result = json.loads(claude_response['body'].read())
    generated_content = claude_result['content'][0]['text']
    
    # Update DynamoDB with generated content
    table.update_item(
        Key={'DocumentId': document_id},
        UpdateExpression=f'SET {section_type}_response = :content',
        ExpressionAttributeValues={':content': generated_content}
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'documentId': document_id,
            'sectionType': section_type,
            'generatedContent': generated_content
        })
    }
```

### Step 3: Step Functions Workflow

#### 3.1 RFP Processing Workflow
```json
{
  "Comment": "RFP/RFI Processing Workflow",
  "StartAt": "ProcessDocument",
  "States": {
    "ProcessDocument": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:ProcessRFPDocument",
      "Next": "GenerateResponses"
    },
    "GenerateResponses": {
      "Type": "Parallel",
      "Branches": [
        {
          "StartAt": "TechnicalApproach",
          "States": {
            "TechnicalApproach": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:GenerateRFPResponse",
              "Parameters": {
                "documentId.$": "$.documentId",
                "sectionType": "technical_approach"
              },
              "End": true
            }
          }
        },
        {
          "StartAt": "PastPerformance",
          "States": {
            "PastPerformance": {
              "Type": "Task",
              "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:GenerateRFPResponse",
              "Parameters": {
                "documentId.$": "$.documentId",
                "sectionType": "past_performance"
              },
              "End": true
            }
          }
        }
      ],
      "Next": "NotifyCompletion"
    },
    "NotifyCompletion": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sns:publish",
      "Parameters": {
        "TopicArn": "arn:aws:sns:REGION:ACCOUNT:rfp-completion",
        "Message": "RFP response generation completed"
      },
      "End": true
    }
  }
}
```

### Step 4: Frontend Integration

#### 4.1 React Component Example
```javascript
import React, { useState } from 'react';
import axios from 'axios';

const RFPUploader = () => {
  const [file, setFile] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [results, setResults] = useState(null);

  const handleFileUpload = async (event) => {
    const selectedFile = event.target.files[0];
    setFile(selectedFile);
    
    if (selectedFile) {
      setProcessing(true);
      
      // Upload to S3 via API Gateway
      const formData = new FormData();
      formData.append('file', selectedFile);
      
      try {
        const response = await axios.post('/api/upload-rfp', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        
        // Start processing workflow
        const workflowResponse = await axios.post('/api/process-rfp', {
          documentId: response.data.documentId
        });
        
        setResults(workflowResponse.data);
      } catch (error) {
        console.error('Upload failed:', error);
      } finally {
        setProcessing(false);
      }
    }
  };

  return (
    <div className="rfp-uploader">
      <h2>Upload RFP/RFI Document</h2>
      <input 
        type="file" 
        accept=".pdf,.doc,.docx" 
        onChange={handleFileUpload}
        disabled={processing}
      />
      
      {processing && (
        <div className="processing">
          <p>Processing document with Amazon Nova...</p>
          <p>Generating responses with Claude 4...</p>
        </div>
      )}
      
      {results && (
        <div className="results">
          <h3>Generated Response Sections:</h3>
          <div className="section">
            <h4>Technical Approach</h4>
            <p>{results.technicalApproach}</p>
          </div>
          <div className="section">
            <h4>Past Performance</h4>
            <p>{results.pastPerformance}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default RFPUploader;
```

### Step 5: Deployment Commands

#### 5.1 Deploy Infrastructure
```bash
# Deploy using AWS SAM or CDK
sam build
sam deploy --guided

# Or using Terraform
terraform init
terraform plan
terraform apply
```

#### 5.2 Configure API Gateway
```bash
# Create API Gateway with Lambda integration
aws apigateway create-rest-api --name rfp-rfi-api
aws apigateway create-resource --rest-api-id API_ID --parent-id ROOT_ID --path-part upload-rfp
```

## Testing the Platform

### Test Document Upload
```bash
curl -X POST https://your-api-gateway-url/upload-rfp \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample-rfp.pdf"
```

### Monitor Processing
```bash
# Check CloudWatch logs
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/ProcessRFP"

# Monitor Step Functions execution
aws stepfunctions list-executions --state-machine-arn YOUR_STATE_MACHINE_ARN
```

## Next Steps
1. Customize the Lambda functions for your specific RFP requirements
2. Build out the frontend with your preferred framework
3. Add authentication and user management
4. Implement the knowledge base with your historical proposals
5. Set up monitoring and alerting
6. Configure backup and disaster recovery

This implementation provides a solid foundation for your RFP/RFI GenAI platform using Amazon Nova and Claude 4.
