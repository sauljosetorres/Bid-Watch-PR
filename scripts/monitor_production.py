#!/usr/bin/env python3
"""
Monitor production deployment status
"""

import boto3
import json
import time
import requests

# Configuration
DISTRIBUTION_ID = 'E2FE0ZPPWM9D96'
DOMAIN_NAME = 'df4l0r2r8ch63.cloudfront.net'
PRODUCTION_URL = f'https://{DOMAIN_NAME}'

def check_cloudfront_status():
    """Check CloudFront distribution deployment status"""
    
    cloudfront = boto3.client('cloudfront')
    
    try:
        response = cloudfront.get_distribution(Id=DISTRIBUTION_ID)
        distribution = response['Distribution']
        
        status = distribution['Status']
        domain = distribution['DomainName']
        enabled = distribution['DistributionConfig']['Enabled']
        
        print(f"📊 CloudFront Status:")
        print(f"   Distribution ID: {DISTRIBUTION_ID}")
        print(f"   Status: {status}")
        print(f"   Domain: {domain}")
        print(f"   Enabled: {enabled}")
        print(f"   URL: {PRODUCTION_URL}")
        
        return status == 'Deployed'
        
    except Exception as e:
        print(f"❌ Error checking CloudFront status: {e}")
        return False

def test_production_url():
    """Test if production URL is accessible"""
    
    try:
        response = requests.get(PRODUCTION_URL, timeout=10)
        
        if response.status_code == 200:
            print(f"✅ Production URL is accessible!")
            print(f"   Status Code: {response.status_code}")
            print(f"   Content Length: {len(response.content)} bytes")
            return True
        else:
            print(f"⚠️  Production URL returned status: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Production URL not accessible yet: {e}")
        return False

def check_backend_health():
    """Check backend Lambda functions health"""
    
    lambda_client = boto3.client('lambda')
    
    functions = [
        'ProcessRFPDocument-prod',
        'GenerateResponse-prod'
    ]
    
    print(f"\\n🔍 Backend Health Check:")
    
    for function_name in functions:
        try:
            response = lambda_client.get_function(FunctionName=function_name)
            
            state = response['Configuration']['State']
            runtime = response['Configuration']['Runtime']
            
            print(f"   {function_name}: {state} ({runtime})")
            
        except Exception as e:
            print(f"   {function_name}: ❌ Error - {e}")

def check_s3_bucket():
    """Check S3 bucket status"""
    
    s3 = boto3.client('s3')
    bucket_name = 'rfp-rfi-frontend-prod-530588481136'
    
    try:
        # List objects in bucket
        response = s3.list_objects_v2(Bucket=bucket_name, MaxKeys=5)
        
        object_count = response.get('KeyCount', 0)
        
        print(f"\\n📦 S3 Bucket Status:")
        print(f"   Bucket: {bucket_name}")
        print(f"   Objects: {object_count}")
        
        if 'Contents' in response:
            print(f"   Sample files:")
            for obj in response['Contents'][:3]:
                print(f"     - {obj['Key']} ({obj['Size']} bytes)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking S3 bucket: {e}")
        return False

def main():
    """Main monitoring function"""
    print("🔍 Production Deployment Monitor")
    print("=" * 35)
    
    # Check CloudFront status
    print("\\n1. Checking CloudFront distribution...")
    cf_ready = check_cloudfront_status()
    
    # Check S3 bucket
    print("\\n2. Checking S3 bucket...")
    s3_ready = check_s3_bucket()
    
    # Check backend health
    print("\\n3. Checking backend functions...")
    check_backend_health()
    
    # Test production URL
    print("\\n4. Testing production URL...")
    url_ready = test_production_url()
    
    # Summary
    print("\\n" + "=" * 35)
    print("📊 DEPLOYMENT STATUS SUMMARY")
    print("=" * 35)
    
    print(f"CloudFront: {'✅ Ready' if cf_ready else '⏳ Deploying'}")
    print(f"S3 Bucket: {'✅ Ready' if s3_ready else '❌ Issues'}")
    print(f"Production URL: {'✅ Accessible' if url_ready else '⏳ Not ready'}")
    
    if cf_ready and url_ready:
        print(f"\\n🎉 PRODUCTION IS READY!")
        print(f"🌐 Access your platform at: {PRODUCTION_URL}")
        
        print(f"\\n🎯 Available Features:")
        print(f"   • Real Claude 3 Haiku AI responses")
        print(f"   • AWS Solutions Architect perspective")
        print(f"   • Download menu (JSON/PDF/Markdown)")
        print(f"   • Global CDN with HTTPS")
        print(f"   • Production-grade security")
        
        print(f"\\n🚀 Ready to use:")
        print(f"   1. Upload RFP/RFI documents")
        print(f"   2. Get AI analysis from Claude")
        print(f"   3. Generate AWS Solutions Architect responses")
        print(f"   4. Download in multiple formats")
        
    else:
        print(f"\\n⏳ Deployment still in progress...")
        print(f"CloudFront distributions typically take 10-15 minutes to deploy")
        print(f"\\nRun this script again in a few minutes to check status")
        
        if not cf_ready:
            print(f"\\n💡 While waiting, you can:")
            print(f"   • Review the deployment configuration")
            print(f"   • Prepare test documents")
            print(f"   • Check AWS CloudFormation console")

if __name__ == "__main__":
    main()
