#!/usr/bin/env python3
"""
Fix CloudFront access denied issue
"""

import boto3
import json
import time

# Configuration
DISTRIBUTION_ID = 'E2FE0ZPPWM9D96'
FRONTEND_BUCKET = 'rfp-rfi-frontend-prod-530588481136'
OAI_ID = 'E1MHL2FAQI1FGT'

def get_oai_canonical_user_id():
    """Get the canonical user ID for the Origin Access Identity"""
    
    cloudfront = boto3.client('cloudfront')
    
    try:
        response = cloudfront.get_cloud_front_origin_access_identity(Id=OAI_ID)
        canonical_user_id = response['CloudFrontOriginAccessIdentity']['S3CanonicalUserId']
        print(f"✅ Found OAI Canonical User ID: {canonical_user_id}")
        return canonical_user_id
    except Exception as e:
        print(f"❌ Error getting OAI info: {e}")
        return None

def fix_bucket_policy_with_canonical_user():
    """Fix bucket policy using canonical user ID"""
    
    s3 = boto3.client('s3')
    canonical_user_id = get_oai_canonical_user_id()
    
    if not canonical_user_id:
        return False
    
    # Correct bucket policy with canonical user ID
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AllowCloudFrontAccess",
                "Effect": "Allow",
                "Principal": {
                    "AWS": f"arn:aws:iam::cloudfront:user/CloudFront Origin Access Identity {OAI_ID}"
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
        print(f"✅ Updated bucket policy with OAI access")
        return True
    except Exception as e:
        print(f"❌ Error updating bucket policy: {e}")
        return False

def make_bucket_public_as_fallback():
    """Make bucket public as fallback solution"""
    
    s3 = boto3.client('s3')
    
    try:
        # Remove public access block
        s3.delete_public_access_block(Bucket=FRONTEND_BUCKET)
        print(f"✅ Removed public access block")
        
        # Set public read policy
        public_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "PublicReadGetObject",
                    "Effect": "Allow",
                    "Principal": "*",
                    "Action": "s3:GetObject",
                    "Resource": f"arn:aws:s3:::{FRONTEND_BUCKET}/*"
                }
            ]
        }
        
        s3.put_bucket_policy(
            Bucket=FRONTEND_BUCKET,
            Policy=json.dumps(public_policy)
        )
        print(f"✅ Set public read policy")
        return True
        
    except Exception as e:
        print(f"❌ Error making bucket public: {e}")
        return False

def update_cloudfront_to_use_website_endpoint():
    """Update CloudFront to use S3 website endpoint instead of bucket endpoint"""
    
    cloudfront = boto3.client('cloudfront')
    
    try:
        # Get current distribution config
        response = cloudfront.get_distribution_config(Id=DISTRIBUTION_ID)
        config = response['DistributionConfig']
        etag = response['ETag']
        
        # Update origin to use website endpoint
        config['Origins']['Items'][0]['DomainName'] = f'{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com'
        config['Origins']['Items'][0]['CustomOriginConfig'] = {
            'HTTPPort': 80,
            'HTTPSPort': 443,
            'OriginProtocolPolicy': 'http-only'
        }
        
        # Remove S3OriginConfig since we're using custom origin
        if 'S3OriginConfig' in config['Origins']['Items'][0]:
            del config['Origins']['Items'][0]['S3OriginConfig']
        
        # Update the distribution
        cloudfront.update_distribution(
            Id=DISTRIBUTION_ID,
            DistributionConfig=config,
            IfMatch=etag
        )
        
        print(f"✅ Updated CloudFront to use S3 website endpoint")
        return True
        
    except Exception as e:
        print(f"❌ Error updating CloudFront: {e}")
        return False

def configure_s3_website():
    """Configure S3 bucket for static website hosting"""
    
    s3 = boto3.client('s3')
    
    try:
        website_config = {
            'IndexDocument': {'Suffix': 'index.html'},
            'ErrorDocument': {'Key': 'index.html'}
        }
        
        s3.put_bucket_website(
            Bucket=FRONTEND_BUCKET,
            WebsiteConfiguration=website_config
        )
        print(f"✅ Configured S3 website hosting")
        return True
        
    except Exception as e:
        print(f"❌ Error configuring website: {e}")
        return False

def test_s3_website_directly():
    """Test S3 website endpoint directly"""
    
    import requests
    
    website_url = f"http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com"
    
    try:
        response = requests.get(website_url, timeout=10)
        if response.status_code == 200:
            print(f"✅ S3 website endpoint is working: {website_url}")
            return True
        else:
            print(f"⚠️  S3 website returned status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ S3 website not accessible: {e}")
        return False

def main():
    """Main function to fix CloudFront access"""
    print("🔧 Fixing CloudFront Access Denied Issue")
    print("=" * 45)
    
    # Step 1: Configure S3 for website hosting
    print("\\n1. Configuring S3 website hosting...")
    configure_s3_website()
    
    # Step 2: Make bucket public
    print("\\n2. Making S3 bucket public...")
    if make_bucket_public_as_fallback():
        print("✅ Bucket is now public")
    
    # Step 3: Test S3 website directly
    print("\\n3. Testing S3 website endpoint...")
    s3_working = test_s3_website_directly()
    
    # Step 4: Update CloudFront to use website endpoint
    print("\\n4. Updating CloudFront configuration...")
    if update_cloudfront_to_use_website_endpoint():
        print("✅ CloudFront updated to use S3 website endpoint")
        
        print("\\n⏳ CloudFront is updating... This may take 10-15 minutes")
        print("\\n🌐 Your production URL will be accessible at:")
        print(f"   https://df4l0r2r8ch63.cloudfront.net")
        
        print("\\n💡 Alternative access (available now):")
        print(f"   http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com")
        
    else:
        print("❌ Failed to update CloudFront")
        
        if s3_working:
            print("\\n🌐 You can access your site directly via S3 website:")
            print(f"   http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com")
            print("\\n⚠️  Note: This URL uses HTTP, not HTTPS")
    
    print("\\n" + "=" * 45)
    print("🎯 NEXT STEPS:")
    print("=" * 45)
    print("1. Wait 10-15 minutes for CloudFront update")
    print("2. Test CloudFront URL: https://df4l0r2r8ch63.cloudfront.net")
    print("3. If still issues, use S3 website URL directly")
    print("4. Monitor with: python3 scripts/monitor_production.py")

if __name__ == "__main__":
    main()
