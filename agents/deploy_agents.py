"""
Deploy AI Agents - Creates Lambda functions for all specialized agents
"""
import boto3
import zipfile
import os
import json
from datetime import datetime

def create_deployment_package(agent_name, files):
    """Create deployment ZIP for agent"""
    zip_filename = f"{agent_name}.zip"
    
    with zipfile.ZipFile(zip_filename, 'w') as zip_file:
        for file_path in files:
            if os.path.exists(file_path):
                zip_file.write(file_path, os.path.basename(file_path))
    
    return zip_filename

def deploy_agent(lambda_client, agent_name, zip_file, handler):
    """Deploy individual agent Lambda function"""
    
    function_name = f"{agent_name}-agent"
    
    with open(zip_file, 'rb') as f:
        zip_content = f.read()
    
    try:
        # Try to update existing function
        lambda_client.update_function_code(
            FunctionName=function_name,
            ZipFile=zip_content
        )
        print(f"✅ Updated {function_name}")
        
    except lambda_client.exceptions.ResourceNotFoundException:
        # Create new function
        lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.9',
            Role='arn:aws:iam::530588481136:role/lambda-execution-role',
            Handler=handler,
            Code={'ZipFile': zip_content},
            Description=f'AI Agent for {agent_name} RFP responses',
            Timeout=300,
            MemorySize=512,
            Environment={
                'Variables': {
                    'AGENT_TYPE': agent_name,
                    'S3_BUCKET': 'rfp-rfi-documents-dev-530588481136'
                }
            }
        )
        print(f"✅ Created {function_name}")

def main():
    """Deploy all AI agents"""
    
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    agents = [
        {
            'name': 'complete-rfp',
            'files': ['base_agent.py', 'complete_rfp_agent.py'],
            'handler': 'complete_rfp_agent.lambda_handler'
        },
        {
            'name': 'executive-summary',
            'files': ['base_agent.py', 'executive_summary_agent.py'],
            'handler': 'executive_summary_agent.lambda_handler'
        },
        {
            'name': 'technical-approach',
            'files': ['base_agent.py', 'technical_approach_agent.py'],
            'handler': 'technical_approach_agent.lambda_handler'
        },
        {
            'name': 'clarification-questions',
            'files': ['base_agent.py', 'clarification_questions_agent.py'],
            'handler': 'clarification_questions_agent.lambda_handler'
        },
        {
            'name': 'pricing',
            'files': ['base_agent.py', 'pricing_agent.py'],
            'handler': 'pricing_agent.lambda_handler'
        }
    ]
    
    print("🚀 Deploying AI Agents...")
    
    for agent in agents:
        print(f"\n📦 Packaging {agent['name']} agent...")
        zip_file = create_deployment_package(agent['name'], agent['files'])
        
        print(f"🚀 Deploying {agent['name']} agent...")
        deploy_agent(lambda_client, agent['name'], zip_file, agent['handler'])
        
        # Clean up zip file
        os.remove(zip_file)
    
    # Deploy router
    print(f"\n📦 Packaging agent router...")
    router_zip = create_deployment_package('agent-router', ['agent_router.py'])
    
    print(f"🚀 Deploying agent router...")
    deploy_agent(lambda_client, 'agent-router', router_zip, 'agent_router.lambda_handler')
    os.remove(router_zip)
    
    print(f"\n✅ All agents deployed successfully!")
    print(f"🔗 Update your API Gateway to point to: agent-router-agent")

if __name__ == "__main__":
    main()
