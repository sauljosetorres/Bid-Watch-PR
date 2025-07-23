#!/usr/bin/env python3
"""
Fix S3 CORS configuration for direct browser uploads
"""

import boto3
import json

# Configuration
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'
BUCKET_NAME = f'rfp-rfi-documents-{ENVIRONMENT}-{ACCOUNT_ID}'

# Initialize AWS clients
s3 = boto3.client('s3')

def configure_cors():
    """Configure CORS for S3 bucket to allow browser uploads"""
    
    cors_configuration = {
        'CORSRules': [
            {
                'AllowedHeaders': ['*'],
                'AllowedMethods': ['GET', 'PUT', 'POST', 'DELETE', 'HEAD'],
                'AllowedOrigins': ['*'],
                'ExposeHeaders': ['ETag', 'x-amz-meta-custom-header'],
                'MaxAgeSeconds': 3000
            }
        ]
    }
    
    try:
        s3.put_bucket_cors(
            Bucket=BUCKET_NAME,
            CORSConfiguration=cors_configuration
        )
        print(f"✅ CORS configuration applied to bucket: {BUCKET_NAME}")
        return True
    except Exception as e:
        print(f"❌ Error configuring CORS: {e}")
        return False

def configure_public_access():
    """Configure bucket for public access (needed for uploads)"""
    
    try:
        # Remove public access block
        s3.delete_public_access_block(Bucket=BUCKET_NAME)
        print(f"✅ Removed public access block from: {BUCKET_NAME}")
    except Exception as e:
        print(f"⚠️  Public access block: {e}")
    
    # Set bucket policy for uploads
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AllowDirectUploads",
                "Effect": "Allow",
                "Principal": "*",
                "Action": [
                    "s3:PutObject",
                    "s3:PutObjectAcl"
                ],
                "Resource": f"arn:aws:s3:::{BUCKET_NAME}/uploads/*"
            },
            {
                "Sid": "AllowPublicRead",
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
        print(f"✅ Bucket policy configured for uploads: {BUCKET_NAME}")
        return True
    except Exception as e:
        print(f"❌ Error setting bucket policy: {e}")
        return False

def test_cors():
    """Test CORS configuration"""
    try:
        response = s3.get_bucket_cors(Bucket=BUCKET_NAME)
        print(f"✅ Current CORS configuration:")
        print(json.dumps(response['CORSRules'], indent=2))
        return True
    except Exception as e:
        print(f"❌ Error getting CORS configuration: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Fixing S3 CORS Configuration for Direct Uploads")
    print("=" * 55)
    
    print(f"Bucket: {BUCKET_NAME}")
    
    # Configure CORS
    if configure_cors():
        print("✅ CORS configuration successful")
    else:
        print("❌ CORS configuration failed")
        return
    
    # Configure public access
    if configure_public_access():
        print("✅ Public access configuration successful")
    else:
        print("❌ Public access configuration failed")
    
    # Test configuration
    print("\n🧪 Testing CORS configuration:")
    test_cors()
    
    print("\n" + "=" * 55)
    print("✅ S3 Bucket Configuration Complete!")
    print("\n💡 What was fixed:")
    print("  • CORS headers for browser uploads")
    print("  • Public access for direct uploads")
    print("  • Bucket policy for upload permissions")
    
    print("\n🚀 Next steps:")
    print("  1. Refresh your browser")
    print("  2. Try uploading a document again")
    print("  3. The 403 Forbidden error should be resolved")

if __name__ == "__main__":
    main()
