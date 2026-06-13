import boto3
import os

elbv2 = boto3.client('elbv2')
sns = boto3.client('sns')

SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']
TARGET_GROUP_ARN = os.environ['TARGET_GROUP_ARN']

def lambda_handler(event, context):

    response = elbv2.describe_target_health(
        TargetGroupArn=TARGET_GROUP_ARN
    )

    unhealthy_instances = []

    for target in response['TargetHealthDescriptions']:

        state = target['TargetHealth']['State']

        if state != 'healthy':

            unhealthy_instances.append({
                'InstanceId': target['Target']['Id'],
                'State': state,
                'Reason': target['TargetHealth'].get('Reason', 'N/A')
            })

    if unhealthy_instances:

        message = "Unhealthy instances detected:\n\n"

        for instance in unhealthy_instances:

            message += (
                f"Instance: {instance['InstanceId']}\n"
                f"State: {instance['State']}\n"
                f"Reason: {instance['Reason']}\n\n"
            )

        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='ALB Health Check Alert',
            Message=message
        )

        return {
            'statusCode': 200,
            'message': 'Alert sent'
        }

    return {
        'statusCode': 200,
        'message': 'All instances healthy'
    }
