#!/usr/bin/env python3
"""
Create Lambda function to serve frontend files from S3
"""

import boto3
import json
import zipfile
import tempfile
import os

# Configuration
FRONTEND_BUCKET = 'rfp-rfi-frontend-prod-530588481136'
FUNCTION_NAME = 'ServeRFPFrontend-prod'

def create_lambda_function():
    """Create Lambda function to serve frontend files"""
    
    # Lambda function code
    lambda_code = '''
import json
import boto3
import base64
import mimetypes

s3 = boto3.client('s3')
BUCKET_NAME = 'rfp-rfi-frontend-prod-530588481136'

def lambda_handler(event, context):
    """Serve frontend files from S3"""
    
    try:
        # Get the requested path
        path = event.get('rawPath', '/')
        
        # Default to index.html for root path
        if path == '/' or path == '':
            path = '/index.html'
        
        # Remove leading slash
        s3_key = path.lstrip('/')
        
        # For SPA routing, serve index.html for non-file paths
        if '.' not in s3_key and s3_key != 'index.html':
            s3_key = 'index.html'
        
        # Get file from S3
        try:
            response = s3.get_object(Bucket=BUCKET_NAME, Key=s3_key)
            content = response['Body'].read()
            content_type = response.get('ContentType', 'text/html')
            
        except s3.exceptions.NoSuchKey:
            # File not found, serve index.html for SPA routing
            response = s3.get_object(Bucket=BUCKET_NAME, Key='index.html')
            content = response['Body'].read()
            content_type = 'text/html'
        
        # Determine if content should be base64 encoded
        is_binary = content_type.startswith('image/') or content_type.startswith('application/')
        
        if is_binary:
            body = base64.b64encode(content).decode('utf-8')
        else:
            body = content.decode('utf-8')
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': content_type,
                'Cache-Control': 'public, max-age=31536000' if s3_key != 'index.html' else 'no-cache'
            },
            'body': body,
            'isBase64Encoded': is_binary
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'text/html'},
            'body': f'<html><body><h1>Error</h1><p>{str(e)}</p></body></html>'
        }
'''
    
    # Create deployment package
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write Lambda code
        code_file = os.path.join(temp_dir, 'lambda_function.py')
        with open(code_file, 'w') as f:
            f.write(lambda_code)
        
        # Create ZIP file
        zip_file = os.path.join(temp_dir, 'function.zip')
        with zipfile.ZipFile(zip_file, 'w') as zf:
            zf.write(code_file, 'lambda_function.py')
        
        # Read ZIP content
        with open(zip_file, 'rb') as f:
            zip_content = f.read()
    
    # Create Lambda function
    lambda_client = boto3.client('lambda')
    
    try:
        response = lambda_client.create_function(
            FunctionName=FUNCTION_NAME,
            Runtime='python3.9',
            Role='arn:aws:iam::530588481136:role/lambda-execution-role',  # You may need to create this
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zip_content},
            Description='Serve RFP/RFI Frontend from S3',
            Timeout=30,
            MemorySize=512
        )
        
        print(f"✅ Created Lambda function: {FUNCTION_NAME}")
        return response['FunctionArn']
        
    except Exception as e:
        if 'ResourceConflictException' in str(e):
            # Function already exists, update it
            try:
                lambda_client.update_function_code(
                    FunctionName=FUNCTION_NAME,
                    ZipFile=zip_content
                )
                print(f"✅ Updated existing Lambda function: {FUNCTION_NAME}")
                
                response = lambda_client.get_function(FunctionName=FUNCTION_NAME)
                return response['Configuration']['FunctionArn']
                
            except Exception as update_error:
                print(f"❌ Error updating Lambda function: {update_error}")
                return None
        else:
            print(f"❌ Error creating Lambda function: {e}")
            return None

def create_api_gateway():
    """Create API Gateway to serve the Lambda function"""
    
    apigateway = boto3.client('apigatewayv2')
    
    try:
        # Create HTTP API
        response = apigateway.create_api(
            Name='rfp-rfi-frontend-api',
            Description='RFP/RFI Frontend API',
            ProtocolType='HTTP',
            CorsConfiguration={
                'AllowCredentials': False,
                'AllowHeaders': ['*'],
                'AllowMethods': ['*'],
                'AllowOrigins': ['*'],
                'MaxAge': 86400
            }
        )
        
        api_id = response['ApiId']
        api_endpoint = response['ApiEndpoint']
        
        print(f"✅ Created API Gateway: {api_id}")
        print(f"   Endpoint: {api_endpoint}")
        
        return api_id, api_endpoint
        
    except Exception as e:
        print(f"❌ Error creating API Gateway: {e}")
        return None, None

def create_lambda_integration(api_id, function_arn):
    """Create Lambda integration with API Gateway"""
    
    apigateway = boto3.client('apigatewayv2')
    
    try:
        # Create integration
        integration_response = apigateway.create_integration(
            ApiId=api_id,
            IntegrationType='AWS_PROXY',
            IntegrationUri=function_arn,
            PayloadFormatVersion='2.0'
        )
        
        integration_id = integration_response['IntegrationId']
        
        # Create route for all paths
        route_response = apigateway.create_route(
            ApiId=api_id,
            RouteKey='ANY /{proxy+}',
            Target=f'integrations/{integration_id}'
        )
        
        # Create default route
        apigateway.create_route(
            ApiId=api_id,
            RouteKey='ANY /',
            Target=f'integrations/{integration_id}'
        )
        
        print(f"✅ Created Lambda integration and routes")
        return True
        
    except Exception as e:
        print(f"❌ Error creating integration: {e}")
        return False

def add_lambda_permission(function_name, api_id):
    """Add permission for API Gateway to invoke Lambda"""
    
    lambda_client = boto3.client('lambda')
    
    try:
        lambda_client.add_permission(
            FunctionName=function_name,
            StatementId='api-gateway-invoke',
            Action='lambda:InvokeFunction',
            Principal='apigateway.amazonaws.com',
            SourceArn=f'arn:aws:execute-api:us-east-1:530588481136:{api_id}/*/*'
        )
        
        print(f"✅ Added API Gateway permission to Lambda")
        return True
        
    except Exception as e:
        if 'ResourceConflictException' in str(e):
            print(f"✅ Permission already exists")
            return True
        else:
            print(f"❌ Error adding permission: {e}")
            return False

def main():
    """Main function"""
    print("🚀 Creating Lambda-based Frontend Solution")
    print("=" * 45)
    
    # Step 1: Create Lambda function
    print("\\n1. Creating Lambda function to serve frontend...")
    function_arn = create_lambda_function()
    
    if not function_arn:
        print("❌ Failed to create Lambda function")
        return
    
    # Step 2: Create API Gateway
    print("\\n2. Creating API Gateway...")
    api_id, api_endpoint = create_api_gateway()
    
    if not api_id:
        print("❌ Failed to create API Gateway")
        return
    
    # Step 3: Create integration
    print("\\n3. Creating Lambda integration...")
    if not create_lambda_integration(api_id, function_arn):
        print("❌ Failed to create integration")
        return
    
    # Step 4: Add permissions
    print("\\n4. Adding Lambda permissions...")
    if not add_lambda_permission(FUNCTION_NAME, api_id):
        print("❌ Failed to add permissions")
        return
    
    # Success!
    print("\\n" + "=" * 45)
    print("🎉 LAMBDA FRONTEND SOLUTION CREATED!")
    print("=" * 45)
    
    print(f"\\n🌐 Production URL: {api_endpoint}")
    print(f"📊 API Gateway ID: {api_id}")
    print(f"⚡ Lambda Function: {FUNCTION_NAME}")
    
    print(f"\\n✅ Features Available:")
    print(f"   • HTTPS access (immediate)")
    print(f"   • SPA routing support")
    print(f"   • Proper MIME types")
    print(f"   • Caching headers")
    
    print(f"\\n🚀 Ready to test:")
    print(f"   {api_endpoint}")
    
    # Save deployment info
    deployment_info = {
        'frontend_url': api_endpoint,
        'api_id': api_id,
        'lambda_function': FUNCTION_NAME,
        'deployment_type': 'lambda-apigateway',
        'deployment_time': json.dumps(None, default=str)
    }
    
    with open('/Users/sauljts/Documents/projectos/RFP-RFI/production-deployment-lambda.json', 'w') as f:
        json.dump(deployment_info, f, indent=2)
    
    print(f"\\n💾 Deployment info saved to: production-deployment-lambda.json")

if __name__ == "__main__":
    main()
