#!/usr/bin/env python3
"""
Deploy frontend using CloudFront distribution for better security and performance
"""

import boto3
import json
import time
import uuid

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'
BUCKET_NAME = f'rfp-rfi-frontend-{ENVIRONMENT}-{ACCOUNT_ID}'

# Initialize AWS clients
cloudfront = boto3.client('cloudfront')
s3 = boto3.client('s3')

def create_origin_access_control():
    """Create CloudFront Origin Access Control (newer method)"""
    try:
        response = cloudfront.create_origin_access_control(
            OriginAccessControlConfig={
                'Name': f'rfp-rfi-{ENVIRONMENT}-oac',
                'Description': f'OAC for RFP/RFI Frontend {ENVIRONMENT}',
                'OriginAccessControlOriginType': 's3',
                'SigningBehavior': 'always',
                'SigningProtocol': 'sigv4'
            }
        )
        
        oac_id = response['OriginAccessControl']['Id']
        
        print(f"✅ Created Origin Access Control: {oac_id}")
        return oac_id
        
    except Exception as e:
        print(f"❌ Error creating OAC: {e}")
        return None

def update_bucket_policy_oac(oac_id):
    """Update S3 bucket policy to allow CloudFront OAC access"""
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AllowCloudFrontServicePrincipal",
                "Effect": "Allow",
                "Principal": {
                    "Service": "cloudfront.amazonaws.com"
                },
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{BUCKET_NAME}/*",
                "Condition": {
                    "StringEquals": {
                        "AWS:SourceArn": f"arn:aws:cloudfront::{ACCOUNT_ID}:distribution/*"
                    }
                }
            }
        ]
    }
    
    try:
        s3.put_bucket_policy(
            Bucket=BUCKET_NAME,
            Policy=json.dumps(bucket_policy)
        )
        print(f"✅ Updated bucket policy for CloudFront OAC access")
        return True
    except Exception as e:
        print(f"❌ Error updating bucket policy: {e}")
        return False

def create_cloudfront_distribution(oac_id):
    """Create CloudFront distribution with OAC"""
    distribution_config = {
        'CallerReference': f'rfp-rfi-{ENVIRONMENT}-{int(time.time())}',
        'Comment': f'RFP/RFI Frontend Distribution - {ENVIRONMENT}',
        'DefaultRootObject': 'index.html',
        'Origins': {
            'Quantity': 1,
            'Items': [
                {
                    'Id': f'{BUCKET_NAME}-origin',
                    'DomainName': f'{BUCKET_NAME}.s3.{REGION}.amazonaws.com',
                    'S3OriginConfig': {
                        'OriginAccessIdentity': ''
                    },
                    'OriginAccessControlId': oac_id
                }
            ]
        },
        'DefaultCacheBehavior': {
            'TargetOriginId': f'{BUCKET_NAME}-origin',
            'ViewerProtocolPolicy': 'redirect-to-https',
            'TrustedSigners': {
                'Enabled': False,
                'Quantity': 0
            },
            'ForwardedValues': {
                'QueryString': False,
                'Cookies': {'Forward': 'none'}
            },
            'MinTTL': 0,
            'Compress': True
        },
        'Enabled': True,
        'PriceClass': 'PriceClass_100',
        'CustomErrorResponses': {
            'Quantity': 1,
            'Items': [
                {
                    'ErrorCode': 404,
                    'ResponsePagePath': '/index.html',
                    'ResponseCode': '200',
                    'ErrorCachingMinTTL': 300
                }
            ]
        }
    }
    
    try:
        response = cloudfront.create_distribution(
            DistributionConfig=distribution_config
        )
        
        distribution_id = response['Distribution']['Id']
        domain_name = response['Distribution']['DomainName']
        
        print(f"✅ Created CloudFront distribution: {distribution_id}")
        print(f"🌐 Distribution domain: {domain_name}")
        
        return distribution_id, domain_name
        
    except Exception as e:
        print(f"❌ Error creating CloudFront distribution: {e}")
        return None, None

def wait_for_distribution(distribution_id):
    """Wait for CloudFront distribution to be deployed"""
    print("⏳ Waiting for CloudFront distribution to deploy...")
    
    waiter = cloudfront.get_waiter('distribution_deployed')
    
    try:
        waiter.wait(
            Id=distribution_id,
            WaiterConfig={
                'Delay': 30,
                'MaxAttempts': 20
            }
        )
        print("✅ CloudFront distribution deployed successfully!")
        return True
    except Exception as e:
        print(f"⚠️ Distribution deployment taking longer than expected: {e}")
        return False

def main():
    """Main deployment function"""
    print("🚀 Deploying RFP/RFI Frontend with CloudFront")
    print("=" * 50)
    
    # Create Origin Access Control
    oac_id = create_origin_access_control()
    if not oac_id:
        return
    
    # Update bucket policy
    if not update_bucket_policy_oac(oac_id):
        return
    
    # Create CloudFront distribution
    distribution_id, domain_name = create_cloudfront_distribution(oac_id)
    if not distribution_id:
        return
    
    # Wait for deployment (optional - can take 15-20 minutes)
    print("\n📝 Note: CloudFront deployment can take 15-20 minutes to complete.")
    print("You can check the status in the AWS Console or wait here.")
    
    user_input = input("\nWait for deployment to complete? (y/n): ").lower()
    if user_input == 'y':
        wait_for_distribution(distribution_id)
    
    print("\n" + "=" * 50)
    print("✅ Frontend deployment completed!")
    print(f"🌐 CloudFront URL: https://{domain_name}")
    print(f"📊 Distribution ID: {distribution_id}")
    print("\n💡 Next steps:")
    print("  1. Wait for CloudFront deployment to complete (if not done)")
    print("  2. Update API_BASE_URL in your React app")
    print("  3. Test the frontend interface")
    print("  4. Consider setting up a custom domain")

if __name__ == "__main__":
    main()
