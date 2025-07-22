# Deployment Guide

## Overview
This guide covers deploying the RFP/RFI GenAI Platform to AWS using various Infrastructure as Code (IaC) approaches.

## Prerequisites
- AWS Account with appropriate permissions
- AWS CLI configured
- Docker installed (for SAM)
- Terraform or SAM CLI installed

## Deployment Options

### Option 1: AWS SAM (Recommended)

#### 1. Install SAM CLI
```bash
# macOS
brew install aws-sam-cli

# Windows
choco install aws-sam-cli

# Linux
pip install aws-sam-cli
```

#### 2. Deploy Infrastructure
```bash
cd infrastructure/sam
sam build
sam deploy --guided
```

#### 3. Configure Parameters
During guided deployment, provide:
- Stack name: `rfp-rfi-platform`
- AWS Region: `us-east-1`
- Bedrock models: `anthropic.claude-3-5-sonnet-20241022-v2:0`
- S3 bucket names (will be created)

### Option 2: Terraform

#### 1. Initialize Terraform
```bash
cd infrastructure/terraform
terraform init
```

#### 2. Plan Deployment
```bash
terraform plan -var-file="prod.tfvars"
```

#### 3. Apply Configuration
```bash
terraform apply -var-file="prod.tfvars"
```

## Environment Configuration

### Development Environment
```bash
# Set environment variables
export ENVIRONMENT=dev
export AWS_REGION=us-east-1
export BEDROCK_REGION=us-east-1

# Deploy with dev settings
sam deploy --parameter-overrides Environment=dev
```

### Production Environment
```bash
# Set production variables
export ENVIRONMENT=prod
export AWS_REGION=us-east-1

# Deploy with production settings
sam deploy --parameter-overrides Environment=prod
```

## Post-Deployment Steps

### 1. Enable Bedrock Models
```bash
# List available models
aws bedrock list-foundation-models --region us-east-1

# Enable Claude 4 if not already enabled
aws bedrock put-model-invocation-logging-configuration \
  --region us-east-1 \
  --logging-config file://bedrock-logging.json
```

### 2. Upload Knowledge Base
```bash
# Upload sample documents to knowledge base
aws s3 sync ./sample-knowledge-base/ s3://your-knowledge-bucket/
```

### 3. Configure API Gateway
```bash
# Get API Gateway URL
aws apigateway get-rest-apis --query 'items[?name==`rfp-rfi-api`].id' --output text
```

## Frontend Deployment

### Option 1: AWS Amplify
```bash
# Install Amplify CLI
npm install -g @aws-amplify/cli

# Initialize Amplify
cd frontend
amplify init

# Deploy frontend
amplify publish
```

### Option 2: S3 + CloudFront
```bash
# Build frontend
cd frontend
npm run build

# Deploy to S3
aws s3 sync build/ s3://your-frontend-bucket/
```

## Monitoring and Logging

### CloudWatch Logs
```bash
# View Lambda logs
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/rfp"

# Stream logs in real-time
aws logs tail /aws/lambda/ProcessRFPDocument --follow
```

## Troubleshooting

### Common Issues

1. **Bedrock Access Denied**
   ```bash
   # Check Bedrock service availability in region
   aws bedrock list-foundation-models --region us-east-1
   ```

2. **Lambda Timeout**
   ```bash
   # Increase timeout for processing functions
   aws lambda update-function-configuration \
     --function-name ProcessRFPDocument \
     --timeout 300
   ```

This deployment guide provides comprehensive instructions for deploying and managing the RFP/RFI GenAI Platform in production environments.
