#!/usr/bin/env python3
"""
Fix S3 website access for the frontend
"""

import boto3
import json

# Configuration
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'
BUCKET_NAME = f'rfp-rfi-frontend-{ENVIRONMENT}-{ACCOUNT_ID}'

# Initialize AWS clients
s3 = boto3.client('s3')

def configure_s3_website():
    """Configure S3 bucket for static website hosting"""
    
    try:
        # Configure website hosting
        website_config = {
            'IndexDocument': {'Suffix': 'index.html'},
            'ErrorDocument': {'Key': 'index.html'}
        }
        
        s3.put_bucket_website(
            Bucket=BUCKET_NAME,
            WebsiteConfiguration=website_config
        )
        print(f"✅ Website configuration applied to: {BUCKET_NAME}")
        
    except Exception as e:
        print(f"❌ Error configuring website: {e}")

def remove_public_access_block():
    """Remove public access block to allow website access"""
    
    try:
        s3.delete_public_access_block(Bucket=BUCKET_NAME)
        print(f"✅ Removed public access block from: {BUCKET_NAME}")
        
    except Exception as e:
        print(f"⚠️  Public access block: {e}")

def set_bucket_policy():
    """Set bucket policy for public read access"""
    
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadGetObject",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{BUCKET_NAME}/*"
            }
        ]
    }
    
    try:
        s3.put_bucket_policy(
            Bucket=BUCKET_NAME,
            Policy=json.dumps(bucket_policy)
        )
        print(f"✅ Bucket policy set for public read access: {BUCKET_NAME}")
        
    except Exception as e:
        print(f"❌ Error setting bucket policy: {e}")

def test_website_access():
    """Test if the website is accessible"""
    
    import requests
    
    website_url = f"http://{BUCKET_NAME}.s3-website-us-east-1.amazonaws.com"
    
    try:
        response = requests.get(website_url, timeout=10)
        if response.status_code == 200:
            print(f"✅ Website is accessible: {website_url}")
            return True
        else:
            print(f"⚠️  Website returned status {response.status_code}: {website_url}")
            return False
    except Exception as e:
        print(f"❌ Error testing website access: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Fixing S3 Website Access")
    print("=" * 30)
    
    print(f"Bucket: {BUCKET_NAME}")
    print(f"Website URL: http://{BUCKET_NAME}.s3-website-us-east-1.amazonaws.com")
    
    # Configure website hosting
    print("\n1. Configuring website hosting...")
    configure_s3_website()
    
    # Remove public access block
    print("\n2. Removing public access block...")
    remove_public_access_block()
    
    # Set bucket policy
    print("\n3. Setting bucket policy...")
    set_bucket_policy()
    
    # Test access
    print("\n4. Testing website access...")
    if test_website_access():
        print("\n🎉 S3 Website is now accessible!")
        print(f"\n🌐 Frontend URL: http://{BUCKET_NAME}.s3-website-us-east-1.amazonaws.com")
        print("\n✅ Features available:")
        print("  • Real AI document analysis")
        print("  • Claude 3 Haiku response generation")
        print("  • Download menu with JSON/PDF/Markdown")
        print("  • AWS Solutions Architect responses")
    else:
        print("\n⚠️  Website may need a few minutes to become accessible")
        print("Try the URL in a few minutes")

if __name__ == "__main__":
    main()
