#!/usr/bin/env python3
"""
Create CloudFront distribution for secure S3 website access
"""

import boto3
import json
import time

# Configuration
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'
BUCKET_NAME = f'rfp-rfi-frontend-{ENVIRONMENT}-{ACCOUNT_ID}'

def create_cloudfront_distribution():
    """Create CloudFront distribution for S3 bucket"""
    
    cloudfront = boto3.client('cloudfront')
    
    distribution_config = {
        'CallerReference': f'rfp-frontend-{int(time.time())}',
        'Comment': 'RFP/RFI Frontend Distribution',
        'DefaultCacheBehavior': {
            'TargetOriginId': 'S3-rfp-frontend',
            'ViewerProtocolPolicy': 'redirect-to-https',
            'TrustedSigners': {
                'Enabled': False,
                'Quantity': 0
            },
            'ForwardedValues': {
                'QueryString': False,
                'Cookies': {'Forward': 'none'}
            },
            'MinTTL': 0
        },
        'Origins': {
            'Quantity': 1,
            'Items': [
                {
                    'Id': 'S3-rfp-frontend',
                    'DomainName': f'{BUCKET_NAME}.s3.amazonaws.com',
                    'S3OriginConfig': {
                        'OriginAccessIdentity': ''
                    }
                }
            ]
        },
        'Enabled': True,
        'DefaultRootObject': 'index.html'
    }
    
    try:
        response = cloudfront.create_distribution(
            DistributionConfig=distribution_config
        )
        
        distribution_id = response['Distribution']['Id']
        domain_name = response['Distribution']['DomainName']
        
        print(f"✅ CloudFront distribution created!")
        print(f"Distribution ID: {distribution_id}")
        print(f"Domain Name: {domain_name}")
        print(f"URL: https://{domain_name}")
        
        return domain_name
        
    except Exception as e:
        print(f"❌ Error creating CloudFront distribution: {e}")
        return None

def main():
    """Main function"""
    print("☁️ Creating CloudFront Distribution for Frontend")
    print("=" * 50)
    
    domain = create_cloudfront_distribution()
    
    if domain:
        print(f"\n🎉 Frontend will be available at: https://{domain}")
        print("\n⏳ Note: CloudFront deployment takes 10-15 minutes")
        print("The distribution needs time to propagate globally")
    else:
        print("\n❌ Failed to create CloudFront distribution")

if __name__ == "__main__":
    main()
