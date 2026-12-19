import boto3

ec2 = boto3.client("ec2")
sns = boto3.client("sns")

TOPIC_ARN = "YOUR-SNS-TOPIC-ARN"

def lambda_handler(event, context):
    response = ec2.describe_instances(
        Filters=[
            {"Name": "tag:AutoStop", "Values": ["true"]},
            {"Name": "instance-state-name", "Values": ["running"]},
        ]
    )

    ids = []
    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            ids.append(instance["InstanceId"])

    if ids:
        ec2.stop_instances(InstanceIds=ids)
        message = "Cost Guard stopped these servers:\n" + "\n".join(ids)
    else:
        message = "Cost Guard checked: no running servers with AutoStop=true."

    sns.publish(
        TopicArn=TOPIC_ARN,
        Subject="Cost Guard report",
        Message=message,
    )
    print(message)
    return {"stopped": ids}