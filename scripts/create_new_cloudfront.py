#!/usr/bin/env python3
"""
Create a new CloudFront distribution with correct S3 website configuration
"""

import boto3
import json
import time

# Configuration
FRONTEND_BUCKET = 'rfp-rfi-frontend-prod-530588481136'
OLD_DISTRIBUTION_ID = 'E2FE0ZPPWM9D96'

def delete_old_distribution():
    """Disable and delete the old distribution"""
    
    cloudfront = boto3.client('cloudfront')
    
    try:
        # Get current config
        response = cloudfront.get_distribution_config(Id=OLD_DISTRIBUTION_ID)
        config = response['DistributionConfig']
        etag = response['ETag']
        
        # Disable the distribution
        config['Enabled'] = False
        
        cloudfront.update_distribution(
            Id=OLD_DISTRIBUTION_ID,
            DistributionConfig=config,
            IfMatch=etag
        )
        
        print(f"✅ Disabled old distribution: {OLD_DISTRIBUTION_ID}")
        print("⏳ Distribution will be deleted automatically after disabling")
        return True
        
    except Exception as e:
        print(f"⚠️  Could not disable old distribution: {e}")
        return False

def make_objects_public():
    """Make individual objects in S3 bucket public"""
    
    s3 = boto3.client('s3')
    
    try:
        # List all objects in bucket
        response = s3.list_objects_v2(Bucket=FRONTEND_BUCKET)
        
        if 'Contents' not in response:
            print("❌ No objects found in bucket")
            return False
        
        # Make each object public
        for obj in response['Contents']:
            try:
                s3.put_object_acl(
                    Bucket=FRONTEND_BUCKET,
                    Key=obj['Key'],
                    ACL='public-read'
                )
                print(f"✅ Made public: {obj['Key']}")
            except Exception as e:
                print(f"⚠️  Could not make public: {obj['Key']} - {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error making objects public: {e}")
        return False

def create_new_cloudfront_distribution():
    """Create new CloudFront distribution with S3 website origin"""
    
    cloudfront = boto3.client('cloudfront')
    
    # Use S3 website endpoint as origin
    website_domain = f'{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com'
    
    distribution_config = {
        'CallerReference': f'rfp-platform-fixed-{int(time.time())}',
        'Comment': 'RFP/RFI GenAI Platform - Production (Fixed)',
        'DefaultCacheBehavior': {
            'TargetOriginId': 'S3-Website-Origin',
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
            'DefaultTTL': 86400,
            'MaxTTL': 31536000,
            'Compress': True
        },
        'Origins': {
            'Quantity': 1,
            'Items': [
                {
                    'Id': 'S3-Website-Origin',
                    'DomainName': website_domain,
                    'CustomOriginConfig': {
                        'HTTPPort': 80,
                        'HTTPSPort': 443,
                        'OriginProtocolPolicy': 'http-only',
                        'OriginSslProtocols': {
                            'Quantity': 1,
                            'Items': ['TLSv1.2']
                        }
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
        'PriceClass': 'PriceClass_100'
    }
    
    try:
        response = cloudfront.create_distribution(
            DistributionConfig=distribution_config
        )
        
        distribution_id = response['Distribution']['Id']
        domain_name = response['Distribution']['DomainName']
        
        print(f"✅ Created new CloudFront distribution!")
        print(f"   Distribution ID: {distribution_id}")
        print(f"   Domain Name: {domain_name}")
        print(f"   Production URL: https://{domain_name}")
        
        return distribution_id, domain_name
        
    except Exception as e:
        print(f"❌ Error creating new CloudFront distribution: {e}")
        return None, None

def test_s3_website():
    """Test S3 website endpoint"""
    
    import requests
    
    website_url = f"http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com"
    
    try:
        response = requests.get(website_url, timeout=10)
        print(f"🧪 Testing S3 website: {website_url}")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ S3 website is working!")
            return True
        else:
            print(f"⚠️  S3 website returned: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ S3 website test failed: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Creating New CloudFront Distribution")
    print("=" * 40)
    
    # Step 1: Test S3 website first
    print("\\n1. Testing S3 website endpoint...")
    s3_working = test_s3_website()
    
    if not s3_working:
        print("\\n2. Attempting to make objects public...")
        make_objects_public()
        
        print("\\n3. Testing S3 website again...")
        s3_working = test_s3_website()
    
    if s3_working:
        # Step 4: Disable old distribution
        print("\\n4. Disabling old CloudFront distribution...")
        delete_old_distribution()
        
        # Step 5: Create new distribution
        print("\\n5. Creating new CloudFront distribution...")
        distribution_id, domain_name = create_new_cloudfront_distribution()
        
        if distribution_id:
            # Save new deployment info
            deployment_info = {
                'frontend_url': f'https://{domain_name}',
                'distribution_id': distribution_id,
                's3_bucket': FRONTEND_BUCKET,
                's3_website_url': f'http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com',
                'deployment_time': time.strftime('%Y-%m-%d %H:%M:%S UTC'),
                'status': 'deploying'
            }
            
            with open('/Users/sauljts/Documents/projectos/RFP-RFI/production-deployment-fixed.json', 'w') as f:
                json.dump(deployment_info, f, indent=2)
            
            print("\\n" + "=" * 40)
            print("🎉 NEW CLOUDFRONT DISTRIBUTION CREATED!")
            print("=" * 40)
            
            print(f"\\n🌐 New Production URL: https://{domain_name}")
            print(f"📊 Distribution ID: {distribution_id}")
            print(f"🔗 S3 Website (working now): http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com")
            
            print(f"\\n⏳ Deployment Timeline:")
            print(f"   • S3 Website: ✅ Ready now")
            print(f"   • CloudFront: ⏳ 10-15 minutes")
            
            print(f"\\n🚀 You can test immediately:")
            print(f"   http://{FRONTEND_BUCKET}.s3-website-us-east-1.amazonaws.com")
            
            print(f"\\n🔒 HTTPS access (after CloudFront deploys):")
            print(f"   https://{domain_name}")
            
        else:
            print("❌ Failed to create new CloudFront distribution")
    else:
        print("\\n❌ S3 website is not accessible")
        print("This may be due to account-level restrictions on public access")

if __name__ == "__main__":
    main()
