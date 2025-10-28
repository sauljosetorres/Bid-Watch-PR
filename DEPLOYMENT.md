# Deployment Guide - RFP/RFI GenAI Platform

## Prerequisites

1. **AWS Account Setup**
   - AWS Account with administrative permissions
   - AWS CLI installed and configured
   - AWS SAM CLI installed

2. **Required Tools**
   ```bash
   # Install AWS CLI
   curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
   unzip awscliv2.zip
   sudo ./aws/install
   
   # Install AWS SAM CLI
   pip install aws-sam-cli
   
   # Verify installations
   aws --version
   sam --version
   ```

3. **Configure AWS Credentials**
   ```bash
   aws configure
   # Enter your AWS Access Key ID
   # Enter your AWS Secret Access Key
   # Enter your default region (us-east-1 recommended)
   # Enter output format (json)
   ```

## Step-by-Step Deployment

### 0. Clone the Repository

```bash
git clone https://github.com/sauljosetorres/Bid-Watch-PR.git
cd RFP-RFI
```

### 1. Enable Amazon Bedrock Models

Before deploying, ensure you have access to Amazon Nova Pro:

```bash
# List available models
aws bedrock list-foundation-models --region us-east-1

# If Nova Pro is not available, request access in the AWS Console:
# 1. Go to Amazon Bedrock console
# 2. Navigate to Model access
# 3. Request access to Amazon Nova Pro
```

### 2. Deploy the Infrastructure

```bash
# Navigate to the SAM template directory
cd infrastructure/sam

# Build the SAM application
sam build

# Deploy with guided configuration (first time only)
sam deploy --guided

# You'll be prompted for:
# - Stack Name: rfp-rfi-platform
# - AWS Region: us-east-1 (or your preferred region)
# - Environment: dev (or staging/prod)
# - BedrockRegion: us-east-1
# - Confirm changes before deploy: Y
# - Allow SAM to create IAM roles: Y
# - Save parameters to samconfig.toml: Y
```

### 3. Verify Deployment

After successful deployment, verify the resources:

```bash
# List CloudFormation stacks
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE

# Get stack outputs
aws cloudformation describe-stacks --stack-name rfp-rfi-platform --query 'Stacks[0].Outputs'
```

### 4. Test the Deployment

1. **Upload a test document to S3**:
   ```bash
   # Get the document bucket name from stack outputs
   BUCKET_NAME=$(aws cloudformation describe-stacks --stack-name rfp-rfi-platform --query 'Stacks[0].Outputs[?OutputKey==`DocumentStorageBucket`].OutputValue' --output text)
   
   # Upload a test document
   aws s3 cp test-rfp.txt s3://$BUCKET_NAME/
   ```

2. **Check DynamoDB for processed metadata**:
   ```bash
   # List items in the metadata table
   aws dynamodb scan --table-name RFP-Metadata-dev
   ```

3. **Monitor Lambda function logs**:
   ```bash
   # View logs for the processing function
   aws logs describe-log-groups --log-group-name-prefix /aws/lambda/ProcessRFPDocument
   ```

## Environment-Specific Deployments

### Development Environment
```bash
sam deploy --parameter-overrides Environment=dev
```

### Staging Environment
```bash
sam deploy --parameter-overrides Environment=staging
```

### Production Environment
```bash
sam deploy --parameter-overrides Environment=prod
```

## Troubleshooting

### Common Issues

1. **Bedrock Access Denied**
   - Ensure you have requested access to Nova Pro in the Bedrock console
   - Check that your region supports Nova Pro

2. **Lambda Function Timeout**
   - The default timeout is 300 seconds (5 minutes)
   - For large documents, you may need to increase this in the template

3. **S3 Bucket Already Exists**
   - Bucket names must be globally unique
   - The template uses your account ID to ensure uniqueness

4. **IAM Permissions**
   - Ensure your AWS credentials have permissions to create:
     - Lambda functions
     - S3 buckets
     - DynamoDB tables
     - Step Functions
     - IAM roles

### Cleanup

To remove all resources:

```bash
# Delete the CloudFormation stack
aws cloudformation delete-stack --stack-name rfp-rfi-platform

# Empty S3 buckets first (they won't delete if they contain objects)
aws s3 rm s3://rfp-rfi-documents-dev-{ACCOUNT-ID} --recursive
aws s3 rm s3://rfp-rfi-knowledge-dev-{ACCOUNT-ID} --recursive
aws s3 rm s3://rfp-rfi-responses-dev-{ACCOUNT-ID} --recursive
```

## Next Steps

After successful deployment:

1. **Set up the frontend** (if needed):
   ```bash
   cd frontend
   npm install
   npm start
   ```

2. **Configure notifications**:
   - Subscribe to the SNS topic for processing notifications

3. **Upload knowledge base documents**:
   - Add company information and previous proposals to the knowledge base bucket

4. **Test the complete workflow**:
   - Upload an RFP document
   - Monitor the Step Functions execution
   - Check generated responses in the responses bucket

## Monitoring and Maintenance

- **CloudWatch Logs**: Monitor Lambda function execution
- **CloudWatch Metrics**: Track function performance and errors
- **X-Ray Tracing**: Enable for detailed request tracing
- **Cost Monitoring**: Set up billing alerts for cost control
