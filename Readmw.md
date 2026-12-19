# AWS Cost Guard

A serverless tool that automatically stops forgotten EC2 servers and emails a report.

## The Problem
Developers forget to stop EC2 instances, and they quietly keep billing.
Cost Guard stops only the instances I mark as safe to stop, every night, and tells me what it did.

## Architecture
```
EventBridge (nightly schedule) → Lambda (Python) → EC2 (stop tagged instances)
                                      ↓
                                SNS → Email report
```

## How It Works
1. EventBridge triggers the Lambda on a schedule
2. Lambda lists running instances tagged `AutoStop = true`
3. It stops them
4. It publishes a summary to an SNS topic, which emails me

## AWS Services Used
- **Lambda**: runs the logic only when triggered
- **EventBridge**: the schedule
- **EC2**: the servers being managed
- **SNS**: email notifications
- **IAM**: least-privilege execution role
- **CloudWatch Logs**: debugging

## Safety Design
- Only instances tagged `AutoStop = true` are touched
- The tag rule is enforced twice: in the code filter and in an IAM `Condition` (`aws:ResourceTag/AutoStop`), so even a bug cannot stop untagged servers
- Instances are stopped, never terminated, so data is kept
- Safe to run repeatedly: a second run finds nothing to stop
- No public Function URL, since nobody needs to call it
- Test servers had no key pair and no inbound rules, so they could not be reached

## IAM Permissions (see `policy.json`)
- `ec2:DescribeInstances` to list servers
- `ec2:StopInstances` only on instances tagged `AutoStop=true`
- `sns:Publish` to one topic only

## How I Built and Tested It
1. Created the SNS topic and confirmed my email subscription
2. Launched two test servers: one tagged `AutoStop=true`, one untagged
3. Built a **read-only** Lambda first that only listed the tagged server
4. Added the stop action and the email report
5. Ran it twice: the first run stopped the tagged server, the second found nothing to stop
6. Added an EventBridge schedule and confirmed it stopped a restarted server with no manual action
7. Confirmed the untagged server was never touched

## Problems I Fixed
- **Permissions were added in two places**: I edited the role's existing policy instead of creating a second one, and made sure the new version was set as default
- **Schedule time zone**: AWS cron uses UTC, so I converted 9:00 PM IST to 15:30 UTC
- **Email spam**: I used a 5-minute schedule only for testing, then switched to nightly

## What I Learned
- Tags are labels that automation can act on
- Least privilege with IAM conditions
- Event-driven design with EventBridge
- Build read-only first, then add actions
- Idempotent design: running it twice is safe

## Screenshots
![Instances after the run](screenshots/ec2-stopped.png)
![Email report](screenshots/email.png)

## Cost
Lambda, EventBridge and SNS usage at this scale stays within the free tier, so it is effectively $0 per month.

## Next Steps
- Support multiple regions
- Add a schedule to start servers each morning
- Define everything as infrastructure as code (SAM or CloudFormation)