#!/bin/bash

# Deploy Frontend to S3 + CloudFront
# This script builds the React app and deploys it to AWS

set -e

ENVIRONMENT=${1:-dev}
REGION=${2:-us-east-1}

echo "🚀 Deploying RFP/RFI Frontend to AWS"
echo "Environment: $ENVIRONMENT"
echo "Region: $REGION"

# Navigate to frontend directory
cd "$(dirname "$0")/../frontend"

# Install dependencies
echo "📦 Installing dependencies..."
npm install

# Build the application
echo "🔨 Building React application..."
npm run build

# Create S3 bucket for frontend hosting
BUCKET_NAME="rfp-rfi-frontend-$ENVIRONMENT-$(aws sts get-caller-identity --query Account --output text)"

echo "🪣 Creating S3 bucket: $BUCKET_NAME"
aws s3 mb s3://$BUCKET_NAME --region $REGION || echo "Bucket already exists"

# Configure bucket for static website hosting
aws s3 website s3://$BUCKET_NAME --index-document index.html --error-document index.html

# Upload build files
echo "⬆️ Uploading files to S3..."
aws s3 sync build/ s3://$BUCKET_NAME --delete

# Set bucket policy for public read access
cat > bucket-policy.json << EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::$BUCKET_NAME/*"
        }
    ]
}
EOF

aws s3api put-bucket-policy --bucket $BUCKET_NAME --policy file://bucket-policy.json
rm bucket-policy.json

# Get website URL
WEBSITE_URL="http://$BUCKET_NAME.s3-website-$REGION.amazonaws.com"

echo "✅ Frontend deployed successfully!"
echo "🌐 Website URL: $WEBSITE_URL"
echo ""
echo "📝 Next steps:"
echo "  1. Update API_BASE_URL in src/App.js with your API Gateway URL"
echo "  2. Consider setting up CloudFront for better performance"
echo "  3. Configure custom domain name"
