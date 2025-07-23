#!/usr/bin/env python3
"""
Set up CloudWatch monitoring and alarms for the RFP/RFI platform
"""

import boto3
import json

# Configuration
REGION = 'us-east-1'
ENVIRONMENT = 'dev'
ACCOUNT_ID = '530588481136'

# Initialize AWS clients
cloudwatch = boto3.client('cloudwatch', region_name=REGION)
sns = boto3.client('sns', region_name=REGION)

def create_sns_topic():
    """Create SNS topic for alerts"""
    topic_name = f'rfp-rfi-alerts-{ENVIRONMENT}'
    
    try:
        response = sns.create_topic(Name=topic_name)
        topic_arn = response['TopicArn']
        print(f"✅ Created SNS topic: {topic_arn}")
        return topic_arn
    except Exception as e:
        print(f"❌ Error creating SNS topic: {e}")
        return None

def create_lambda_alarms(topic_arn):
    """Create CloudWatch alarms for Lambda functions"""
    functions = [
        f'ProcessRFPDocument-{ENVIRONMENT}',
        f'GenerateResponse-{ENVIRONMENT}'
    ]
    
    for function_name in functions:
        # Error rate alarm
        cloudwatch.put_metric_alarm(
            AlarmName=f'{function_name}-ErrorRate',
            ComparisonOperator='GreaterThanThreshold',
            EvaluationPeriods=2,
            MetricName='Errors',
            Namespace='AWS/Lambda',
            Period=300,
            Statistic='Sum',
            Threshold=5.0,
            ActionsEnabled=True,
            AlarmActions=[topic_arn],
            AlarmDescription=f'Error rate alarm for {function_name}',
            Dimensions=[
                {
                    'Name': 'FunctionName',
                    'Value': function_name
                },
            ]
        )
        
        # Duration alarm
        cloudwatch.put_metric_alarm(
            AlarmName=f'{function_name}-Duration',
            ComparisonOperator='GreaterThanThreshold',
            EvaluationPeriods=2,
            MetricName='Duration',
            Namespace='AWS/Lambda',
            Period=300,
            Statistic='Average',
            Threshold=30000.0,  # 30 seconds
            ActionsEnabled=True,
            AlarmActions=[topic_arn],
            AlarmDescription=f'Duration alarm for {function_name}',
            Dimensions=[
                {
                    'Name': 'FunctionName',
                    'Value': function_name
                },
            ]
        )
        
        print(f"✅ Created alarms for {function_name}")

def create_dynamodb_alarms(topic_arn):
    """Create CloudWatch alarms for DynamoDB"""
    table_name = f'RFP-Metadata-{ENVIRONMENT}'
    
    # Throttled requests alarm
    cloudwatch.put_metric_alarm(
        AlarmName=f'{table_name}-ThrottledRequests',
        ComparisonOperator='GreaterThanThreshold',
        EvaluationPeriods=2,
        MetricName='ThrottledRequests',
        Namespace='AWS/DynamoDB',
        Period=300,
        Statistic='Sum',
        Threshold=0.0,
        ActionsEnabled=True,
        AlarmActions=[topic_arn],
        AlarmDescription=f'Throttled requests alarm for {table_name}',
        Dimensions=[
            {
                'Name': 'TableName',
                'Value': table_name
            },
        ]
    )
    
    print(f"✅ Created DynamoDB alarms for {table_name}")

def create_step_functions_alarms(topic_arn):
    """Create CloudWatch alarms for Step Functions"""
    state_machine_name = f'RFPProcessing-{ENVIRONMENT}'
    
    # Failed executions alarm
    cloudwatch.put_metric_alarm(
        AlarmName=f'{state_machine_name}-FailedExecutions',
        ComparisonOperator='GreaterThanThreshold',
        EvaluationPeriods=1,
        MetricName='ExecutionsFailed',
        Namespace='AWS/States',
        Period=300,
        Statistic='Sum',
        Threshold=0.0,
        ActionsEnabled=True,
        AlarmActions=[topic_arn],
        AlarmDescription=f'Failed executions alarm for {state_machine_name}',
        Dimensions=[
            {
                'Name': 'StateMachineArn',
                'Value': f'arn:aws:states:{REGION}:{ACCOUNT_ID}:stateMachine:{state_machine_name}'
            },
        ]
    )
    
    print(f"✅ Created Step Functions alarms for {state_machine_name}")

def create_dashboard():
    """Create CloudWatch dashboard"""
    dashboard_name = f'RFP-RFI-Platform-{ENVIRONMENT}'
    
    dashboard_body = {
        "widgets": [
            {
                "type": "metric",
                "x": 0,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "metrics": [
                        ["AWS/Lambda", "Invocations", "FunctionName", f"ProcessRFPDocument-{ENVIRONMENT}"],
                        [".", "Errors", ".", "."],
                        [".", "Duration", ".", "."]
                    ],
                    "period": 300,
                    "stat": "Average",
                    "region": REGION,
                    "title": "ProcessRFPDocument Function Metrics"
                }
            },
            {
                "type": "metric",
                "x": 12,
                "y": 0,
                "width": 12,
                "height": 6,
                "properties": {
                    "metrics": [
                        ["AWS/Lambda", "Invocations", "FunctionName", f"GenerateResponse-{ENVIRONMENT}"],
                        [".", "Errors", ".", "."],
                        [".", "Duration", ".", "."]
                    ],
                    "period": 300,
                    "stat": "Average",
                    "region": REGION,
                    "title": "GenerateResponse Function Metrics"
                }
            },
            {
                "type": "metric",
                "x": 0,
                "y": 6,
                "width": 12,
                "height": 6,
                "properties": {
                    "metrics": [
                        ["AWS/DynamoDB", "ConsumedReadCapacityUnits", "TableName", f"RFP-Metadata-{ENVIRONMENT}"],
                        [".", "ConsumedWriteCapacityUnits", ".", "."]
                    ],
                    "period": 300,
                    "stat": "Sum",
                    "region": REGION,
                    "title": "DynamoDB Capacity Usage"
                }
            },
            {
                "type": "metric",
                "x": 12,
                "y": 6,
                "width": 12,
                "height": 6,
                "properties": {
                    "metrics": [
                        ["AWS/States", "ExecutionsStarted", "StateMachineArn", f"arn:aws:states:{REGION}:{ACCOUNT_ID}:stateMachine:RFPProcessing-{ENVIRONMENT}"],
                        [".", "ExecutionsSucceeded", ".", "."],
                        [".", "ExecutionsFailed", ".", "."]
                    ],
                    "period": 300,
                    "stat": "Sum",
                    "region": REGION,
                    "title": "Step Functions Executions"
                }
            }
        ]
    }
    
    cloudwatch.put_dashboard(
        DashboardName=dashboard_name,
        DashboardBody=json.dumps(dashboard_body)
    )
    
    print(f"✅ Created CloudWatch dashboard: {dashboard_name}")

def main():
    """Main function to set up monitoring"""
    print("📊 Setting up CloudWatch monitoring for RFP/RFI Platform")
    print("=" * 60)
    
    # Create SNS topic for alerts
    topic_arn = create_sns_topic()
    if not topic_arn:
        print("❌ Failed to create SNS topic. Exiting.")
        return
    
    # Create alarms
    create_lambda_alarms(topic_arn)
    create_dynamodb_alarms(topic_arn)
    create_step_functions_alarms(topic_arn)
    
    # Create dashboard
    create_dashboard()
    
    print("\n" + "=" * 60)
    print("✅ Monitoring setup completed!")
    print(f"\n📧 SNS Topic ARN: {topic_arn}")
    print("\n💡 Next steps:")
    print("  1. Subscribe to the SNS topic to receive alerts")
    print("  2. View the CloudWatch dashboard for real-time metrics")
    print("  3. Adjust alarm thresholds based on your requirements")

if __name__ == "__main__":
    main()
