import boto3
import json
from datetime import datetime

ec2 = boto3.client('ec2')
s3 = boto3.client('s3')

BUCKET_NAME = 'ec2-backup-state-demo'

def lambda_handler(event, context):

    instance_id = event['detail']['instance-id']

    # Get instance information
    response = ec2.describe_instances(
        InstanceIds=[instance_id]
    )

    reservations = response['Reservations']

    instance_info = reservations[0]['Instances'][0]

    # Save metadata to S3
    metadata = {
        "instance_id": instance_id,
        "instance_type": instance_info['InstanceType'],
        "state": instance_info['State']['Name'],
        "launch_time": str(instance_info['LaunchTime']),
        "timestamp": str(datetime.utcnow())
    }

    key = f"instance-backups/{instance_id}.json"

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=json.dumps(metadata, indent=4)
    )

    # Create snapshots of attached EBS volumes
    for mapping in instance_info.get('BlockDeviceMappings', []):
        if 'Ebs' in mapping:

            volume_id = mapping['Ebs']['VolumeId']

            snapshot = ec2.create_snapshot(
                VolumeId=volume_id,
                Description=f"Auto backup before termination of {instance_id}"
            )

            print(
                f"Snapshot created for {volume_id}: "
                f"{snapshot['SnapshotId']}"
            )

    return {
        "statusCode": 200,
        "body": f"Backup initiated for {instance_id}"
    }
