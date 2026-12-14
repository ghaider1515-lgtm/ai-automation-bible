# P23 · Version-aware document intake on AWS

Advanced, 45 minutes offline. Allow additional time for an authorized cloud trial, propagation, observation and teardown. A CPU laptop with Python 3.14 and pip suffices locally. Figures 28.1–28.3 map the event, role and failure paths. Only synthetic one-line text is supported. The classifier picks the closest of four labeled training examples by word-set overlap and sends uncertain work to review. No generative endpoint is enabled.

## Local tests

Run from chapter-28. On Windows use py -3.14 and .venv\\Scripts\\Activate.ps1 in PowerShell. No AWS credentials or local service are required.

```sh
# book-start local
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python build28.py
python check28.py
# book-end local
```

Run `python -m unittest discover -s tests -p test_cloud28.py -v` at the companion root. Optional static validation uses cfn-lint 1.63.0 in a separate environment with `cfn-lint -r us-east-1 -t stack.json`. Regenerate stack.json after changing processor28.py. The embedded function uses the Lambda runtime SDK. The offline SDK lock does not pin the AWS runtime. For a release, bundle tested dependencies using the packaging guide [413].

The fixture event28.json points to letter.txt, represented as version v1 of inbox/A1.txt. Expect four stub tests to pass. A new upload produces one JSON object with review true, route delivery and schema 1. An identical event returns duplicate. A new version of the same key gets a new result.

## Optional account trial with billable resources

The following AWS CLI v2 procedure has not been executed. Use an approved isolated sandbox, temporary credentials from your normal identity service and a budget. A deployment role needs permission to create and remove this stack's CloudFormation, IAM, Lambda, SQS, S3, EventBridge, log and alarm resources and pass its dedicated execution role. Separate operator access is required to inspect output and empty only the disposable bucket. Review the template, generated role, resource policies, region and service limits with the account owner. Use a unique unused stack name. An existing stack could be updated.

```sh
export AWS_REGION=us-east-1
export AWS_DEFAULT_REGION=us-east-1
aws sts get-caller-identity
aws cloudformation deploy --template-file stack.json \
  --stack-name book-doc-lab --capabilities CAPABILITY_IAM \
  --no-execute-changeset
```

Inspect the proposed change set in the console. A change set is an account operation. If authorized, execute the reviewed change set there and wait for CREATE_COMPLETE. Confirm the generated resources, function role and event rule. Allow at least 15 minutes after enabling versioning [425]. Read the Bucket output and compare it to the generated bucket in this stack.

```sh
bucket=$(aws cloudformation describe-stacks \
  --stack-name book-doc-lab \
  --query "Stacks[0].Outputs[?OutputKey=='Bucket'].OutputValue | [0]" \
  --output text)
printf '%s\n' "$bucket"
aws s3api put-object --bucket "$bucket" \
  --key inbox/A1.txt --body letter.txt
```

Use the console to inspect the new reviews/ object and the log group in WorkerLog. Do not use a second upload to simulate duplicate delivery because it creates a distinct version. Use check28.py for repeat processing. For missing results check the region, version ID, rule matches, FailedInvocations, queue age, Lambda errors, throttles and both failure queues. FailedAlarm and UndeliveredAlarm change state at one visible message. There are no notification actions. Watch them in the console. Resolve the cause and verify identity before any manual redrive. A conflict requires a reviewer.

## Cost, boundaries and cleanup

The illustrative 10,000 jobs at 256 MB for 0.5 seconds each cost about $0.023 in Lambda requests and compute before allowances using the example rates in Chapter 28. Estimate S3 objects and requests, retained versions, queue activity, events, alarms, logging and data movement separately for your region. No model fee. Do not rely on alerts as a hard cap.

Use only the dedicated bucket and an approved uploader. Never expose the queue publicly. Credentials are absent from the template. Role permissions limit output to reviews/ but do not independently enforce conditional writes. For shared use enforce the write constraint at storage too. Add authenticated upload, per-tenant separation, source reconciliation and alert routing before a larger trial.

Stop uploads. Disable the event rule and allow queued jobs to drain. Inspect both failure queues, disable the poller and preserve only authorized evidence. In the console empty only the disposable stack bucket, including versions and delete markers [414]. Verify the account, region and stack again. Use CloudFormation Delete on that stack [423]. Check DELETE_COMPLETE, retained logs, buckets and charges. If deletion fails, inspect stack events and remove only confirmed lab remnants. For an unexecuted proposal discard the change set and check whether a review stack remains. Locally deactivate and discard the exercise environment. See solutions.md for the failure drill.
