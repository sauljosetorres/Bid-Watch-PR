#!/usr/bin/env python3
"""
Deploy RFP/RFI Platform to production with CloudFront
"""

import boto3
import json
import time
import uuid

# Configuration
ENVIRONMENT = 'prod'
ACCOUNT_ID = '530588481136'
FRONTEND_BUCKET = f'rfp-rfi-frontend-{ENVIRONMENT}-{ACCOUNT_ID}'
REGION = 'us-east-1'

def create_production_s3_bucket():
    """Create production S3 bucket for frontend"""
    
    s3 = boto3.client('s3', region_name=REGION)
    
    try:
        # Create bucket
        s3.create_bucket(Bucket=FRONTEND_BUCKET)
        print(f"✅ Created production bucket: {FRONTEND_BUCKET}")
        
        # Configure for static website hosting
        website_config = {
            'IndexDocument': {'Suffix': 'index.html'},
            'ErrorDocument': {'Key': 'index.html'}
        }
        
        s3.put_bucket_website(
            Bucket=FRONTEND_BUCKET,
            WebsiteConfiguration=website_config
        )
        print(f"✅ Configured website hosting for: {FRONTEND_BUCKET}")
        
        return True
        
    except Exception as e:
        if 'BucketAlreadyExists' in str(e) or 'BucketAlreadyOwnedByYou' in str(e):
            print(f"✅ Production bucket already exists: {FRONTEND_BUCKET}")
            return True
        else:
            print(f"❌ Error creating bucket: {e}")
            return False

def create_cloudfront_oai():
    """Create CloudFront Origin Access Identity"""
    
    cloudfront = boto3.client('cloudfront')
    
    try:
        response = cloudfront.create_cloud_front_origin_access_identity(
            CloudFrontOriginAccessIdentityConfig={
                'CallerReference': f'rfp-platform-{int(time.time())}',
                'Comment': 'RFP/RFI Platform Origin Access Identity'
            }
        )
        
        oai_id = response['CloudFrontOriginAccessIdentity']['Id']
        print(f"✅ Created Origin Access Identity: {oai_id}")
        return oai_id
        
    except Exception as e:
        print(f"❌ Error creating OAI: {e}")
        return None

def create_cloudfront_distribution(oai_id):
    """Create CloudFront distribution"""
    
    cloudfront = boto3.client('cloudfront')
    
    distribution_config = {
        'CallerReference': f'rfp-platform-prod-{int(time.time())}',
        'Comment': 'RFP/RFI GenAI Platform - Production',
        'DefaultCacheBehavior': {
            'TargetOriginId': 'S3-rfp-frontend-prod',
            'ViewerProtocolPolicy': 'redirect-to-https',
            'TrustedSigners': {
                'Enabled': False,
                'Quantity': 0
            },
            'ForwardedValues': {
                'QueryString': False,
                'Cookies': {'Forward': 'none'},
                'Headers': {
                    'Quantity': 0
                }
            },
            'MinTTL': 0,
            'DefaultTTL': 86400,
            'MaxTTL': 31536000,
            'Compress': True
        },
        'Origins': {
            'Quantity': 1,
            'Items': [
                {
                    'Id': 'S3-rfp-frontend-prod',
                    'DomainName': f'{FRONTEND_BUCKET}.s3.amazonaws.com',
                    'S3OriginConfig': {
                        'OriginAccessIdentity': f'origin-access-identity/cloudfront/{oai_id}'
                    }
                }
            ]
        },
        'Enabled': True,
        'DefaultRootObject': 'index.html',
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
        },
        'PriceClass': 'PriceClass_100'  # Use only US, Canada, and Europe
    }
    
    try:
        response = cloudfront.create_distribution(
            DistributionConfig=distribution_config
        )
        
        distribution_id = response['Distribution']['Id']
        domain_name = response['Distribution']['DomainName']
        
        print(f"✅ Created CloudFront distribution!")
        print(f"   Distribution ID: {distribution_id}")
        print(f"   Domain Name: {domain_name}")
        print(f"   Production URL: https://{domain_name}")
        
        return distribution_id, domain_name
        
    except Exception as e:
        print(f"❌ Error creating CloudFront distribution: {e}")
        return None, None

def update_s3_bucket_policy(oai_id):
    """Update S3 bucket policy for CloudFront access"""
    
    s3 = boto3.client('s3')
    
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AllowCloudFrontAccess",
                "Effect": "Allow",
                "Principal": {
                    "AWS": f"arn:aws:iam::cloudfront:user/CloudFront Origin Access Identity {oai_id}"
                },
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{FRONTEND_BUCKET}/*"
            }
        ]
    }
    
    try:
        s3.put_bucket_policy(
            Bucket=FRONTEND_BUCKET,
            Policy=json.dumps(bucket_policy)
        )
        print(f"✅ Updated S3 bucket policy for CloudFront access")
        return True
        
    except Exception as e:
        print(f"❌ Error updating bucket policy: {e}")
        return False

def deploy_frontend_to_production():
    """Deploy frontend build to production S3 bucket"""
    
    import subprocess
    import os
    
    frontend_dir = '/Users/sauljts/Documents/projectos/RFP-RFI/frontend'
    build_dir = os.path.join(frontend_dir, 'build')
    
    try:
        # Build the frontend
        print("🔨 Building frontend for production...")
        result = subprocess.run(['npm', 'run', 'build'], 
                              cwd=frontend_dir, 
                              capture_output=True, 
                              text=True)
        
        if result.returncode != 0:
            print(f"❌ Frontend build failed: {result.stderr}")
            return False
        
        print("✅ Frontend build completed")
        
        # Deploy to S3
        print(f"📤 Deploying to production bucket: {FRONTEND_BUCKET}")
        result = subprocess.run([
            'aws', 's3', 'sync', build_dir, f's3://{FRONTEND_BUCKET}',
            '--delete',
            '--cache-control', 'max-age=31536000',
            '--exclude', '*.html',
            '--exclude', 'service-worker.js'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ S3 sync failed: {result.stderr}")
            return False
        
        # Deploy HTML files with no-cache
        result = subprocess.run([
            'aws', 's3', 'sync', build_dir, f's3://{FRONTEND_BUCKET}',
            '--cache-control', 'no-cache',
            '--include', '*.html',
            '--include', 'service-worker.js'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Frontend deployed to production S3 bucket")
            return True
        else:
            print(f"❌ HTML files sync failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error deploying frontend: {e}")
        return False

def create_production_backend():
    """Deploy backend Lambda functions for production"""
    
    import subprocess
    import os
    
    sam_dir = '/Users/sauljts/Documents/projectos/RFP-RFI/infrastructure/sam'
    
    try:
        print("🔨 Building backend for production...")
        
        # Build SAM application
        result = subprocess.run(['/Users/sauljts/Library/Python/3.9/bin/sam', 'build'], 
                              cwd=sam_dir, 
                              capture_output=True, 
                              text=True)
        
        if result.returncode != 0:
            print(f"❌ SAM build failed: {result.stderr}")
            return False
        
        print("✅ Backend build completed")
        
        # Deploy to production
        print("🚀 Deploying backend to production...")
        result = subprocess.run([
            '/Users/sauljts/Library/Python/3.9/bin/sam', 'deploy',
            '--stack-name', 'rfp-rfi-platform-prod',
            '--parameter-overrides', f'Environment=prod BedrockRegion={REGION}',
            '--no-confirm-changeset'
        ], cwd=sam_dir, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Backend deployed to production")
            return True
        else:
            print(f"❌ SAM deploy failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error deploying backend: {e}")
        return False

def main():
    """Main deployment function"""
    print("🚀 Deploying RFP/RFI Platform to Production")
    print("=" * 50)
    
    # Step 1: Create production S3 bucket
    print("\\n1. Creating production S3 bucket...")
    if not create_production_s3_bucket():
        return
    
    # Step 2: Deploy backend to production
    print("\\n2. Deploying backend to production...")
    if not create_production_backend():
        return
    
    # Step 3: Build and deploy frontend
    print("\\n3. Building and deploying frontend...")
    if not deploy_frontend_to_production():
        return
    
    # Step 4: Create CloudFront OAI
    print("\\n4. Creating CloudFront Origin Access Identity...")
    oai_id = create_cloudfront_oai()
    if not oai_id:
        return
    
    # Step 5: Update S3 bucket policy
    print("\\n5. Updating S3 bucket policy...")
    if not update_s3_bucket_policy(oai_id):
        return
    
    # Step 6: Create CloudFront distribution
    print("\\n6. Creating CloudFront distribution...")
    distribution_id, domain_name = create_cloudfront_distribution(oai_id)
    if not distribution_id:
        return
    
    # Success summary
    print("\\n" + "=" * 50)
    print("🎉 PRODUCTION DEPLOYMENT SUCCESSFUL!")
    print("=" * 50)
    
    print(f"\\n🌐 Production URLs:")
    print(f"   Frontend: https://{domain_name}")
    print(f"   Backend Stack: rfp-rfi-platform-prod")
    
    print(f"\\n📊 Infrastructure:")
    print(f"   S3 Bucket: {FRONTEND_BUCKET}")
    print(f"   CloudFront ID: {distribution_id}")
    print(f"   Origin Access Identity: {oai_id}")
    
    print(f"\\n⏳ Deployment Status:")
    print(f"   CloudFront: Deploying (10-15 minutes)")
    print(f"   Backend: Ready")
    print(f"   Frontend: Ready")
    
    print(f"\\n🎯 Features Available:")
    print(f"   • Real Claude 3 Haiku AI responses")
    print(f"   • AWS Solutions Architect perspective")
    print(f"   • Download menu (JSON/PDF/Markdown)")
    print(f"   • Global CDN with HTTPS")
    print(f"   • Production-grade security")
    
    print(f"\\n🚀 Next Steps:")
    print(f"   1. Wait 10-15 minutes for CloudFront deployment")
    print(f"   2. Test the production URL: https://{domain_name}")
    print(f"   3. Configure custom domain (optional)")
    print(f"   4. Set up monitoring and alerts")

if __name__ == "__main__":
    main()
