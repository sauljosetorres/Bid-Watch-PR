#!/usr/bin/env python3
"""
Create IAM user and policy for frontend access
"""

import boto3
import json

# Configuration
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'
REGION = 'us-east-1'

# Initialize AWS clients
iam = boto3.client('iam')

def create_frontend_policy():
    """Create IAM policy for frontend access"""
    
    policy_document = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "S3DocumentUpload",
                "Effect": "Allow",
                "Action": [
                    "s3:PutObject",
                    "s3:PutObjectAcl"
                ],
                "Resource": f"arn:aws:s3:::rfp-rfi-documents-{ENVIRONMENT}-{ACCOUNT_ID}/*"
            },
            {
                "Sid": "S3ResponsesRead",
                "Effect": "Allow",
                "Action": [
                    "s3:GetObject"
                ],
                "Resource": f"arn:aws:s3:::rfp-rfi-responses-{ENVIRONMENT}-{ACCOUNT_ID}/*"
            },
            {
                "Sid": "LambdaInvoke",
                "Effect": "Allow",
                "Action": [
                    "lambda:InvokeFunction"
                ],
                "Resource": [
                    f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:ProcessRFPDocument-{ENVIRONMENT}",
                    f"arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:GenerateResponse-{ENVIRONMENT}"
                ]
            },
            {
                "Sid": "DynamoDBAccess",
                "Effect": "Allow",
                "Action": [
                    "dynamodb:GetItem",
                    "dynamodb:PutItem",
                    "dynamodb:UpdateItem"
                ],
                "Resource": f"arn:aws:dynamodb:{REGION}:{ACCOUNT_ID}:table/RFP-Metadata-{ENVIRONMENT}"
            },
            {
                "Sid": "STSGetCallerIdentity",
                "Effect": "Allow",
                "Action": [
                    "sts:GetCallerIdentity"
                ],
                "Resource": "*"
            }
        ]
    }
    
    policy_name = f'RFPFrontendAccess-{ENVIRONMENT}'
    
    try:
        response = iam.create_policy(
            PolicyName=policy_name,
            PolicyDocument=json.dumps(policy_document),
            Description=f'Policy for RFP/RFI Frontend access in {ENVIRONMENT} environment'
        )
        
        policy_arn = response['Policy']['Arn']
        print(f"✅ Created policy: {policy_arn}")
        return policy_arn
        
    except iam.exceptions.EntityAlreadyExistsException:
        # Policy already exists, get its ARN
        policy_arn = f"arn:aws:iam::{ACCOUNT_ID}:policy/{policy_name}"
        print(f"✅ Policy already exists: {policy_arn}")
        return policy_arn
    except Exception as e:
        print(f"❌ Error creating policy: {e}")
        return None

def create_frontend_user(policy_arn):
    """Create IAM user for frontend access"""
    
    username = f'rfp-frontend-user-{ENVIRONMENT}'
    
    try:
        # Create user
        iam.create_user(
            UserName=username,
            Path='/rfp-platform/',
            Tags=[
                {
                    'Key': 'Environment',
                    'Value': ENVIRONMENT
                },
                {
                    'Key': 'Purpose',
                    'Value': 'RFP Frontend Access'
                }
            ]
        )
        print(f"✅ Created user: {username}")
        
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"✅ User already exists: {username}")
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        return None
    
    try:
        # Attach policy to user
        iam.attach_user_policy(
            UserName=username,
            PolicyArn=policy_arn
        )
        print(f"✅ Attached policy to user: {username}")
        
        # Create access keys
        response = iam.create_access_key(UserName=username)
        access_key = response['AccessKey']
        
        print(f"\n🔑 Access Keys Created:")
        print(f"Access Key ID: {access_key['AccessKeyId']}")
        print(f"Secret Access Key: {access_key['SecretAccessKey']}")
        
        return {
            'username': username,
            'accessKeyId': access_key['AccessKeyId'],
            'secretAccessKey': access_key['SecretAccessKey']
        }
        
    except Exception as e:
        print(f"❌ Error configuring user: {e}")
        return None

def main():
    """Main function"""
    print("🔐 Creating IAM User for RFP/RFI Frontend Access")
    print("=" * 50)
    
    # Create policy
    policy_arn = create_frontend_policy()
    if not policy_arn:
        return
    
    # Create user and attach policy
    user_info = create_frontend_user(policy_arn)
    if not user_info:
        return
    
    print("\n" + "=" * 50)
    print("✅ Frontend IAM User Created Successfully!")
    print(f"\n📋 Configuration Details:")
    print(f"Username: {user_info['username']}")
    print(f"Access Key ID: {user_info['accessKeyId']}")
    print(f"Secret Access Key: {user_info['secretAccessKey']}")
    print(f"Region: {REGION}")
    
    print(f"\n💡 Next Steps:")
    print("1. Use these credentials in the frontend AWS configuration")
    print("2. Click the settings button (⚙️) in the web interface")
    print("3. Enter the credentials to enable direct S3 upload")
    print("4. Test document upload and processing")
    
    print(f"\n⚠️  Security Notes:")
    print("- These are programmatic access keys for demo purposes")
    print("- In production, use IAM roles or temporary credentials")
    print("- Store credentials securely and rotate regularly")

if __name__ == "__main__":
    main()
