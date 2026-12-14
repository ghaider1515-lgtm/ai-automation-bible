"""Render a self-contained CloudFormation template from the tested handler."""
from pathlib import Path
import json
HERE = Path(__file__).resolve().parent


def ref(name):
    return {"Ref":name}


def arn(name):
    return {"Fn::GetAtt":[name,"Arn"]}


def sub(text):
    return {"Fn::Sub": text}


def allow(actions, resource):
    return dict(Effect="Allow",Action=actions,Resource=resource)


def policy(statements):
    return {"Version":"2012-10-17","Statement":statements}


def build():
    resources = {}

    def add(name, kind, **props):
        resources[name] = {"Type":"AWS::"+kind, "Properties":props}

    add("Documents","S3::Bucket",VersioningConfiguration={"Status":"Enabled"},
        PublicAccessBlockConfiguration=dict(BlockPublicAcls=True,BlockPublicPolicy=True,
                                           IgnorePublicAcls=True,RestrictPublicBuckets=True),
        NotificationConfiguration={"EventBridgeConfiguration":{"EventBridgeEnabled":True}})
    for name in ("Failed","Undelivered"):
        add(name,"SQS::Queue",SqsManagedSseEnabled=True,MessageRetentionPeriod=1209600)
    add("Jobs","SQS::Queue", VisibilityTimeout=120, SqsManagedSseEnabled=True,
        RedrivePolicy={"deadLetterTargetArn":arn("Failed"),"maxReceiveCount":5})
    add("Arrivals","Events::Rule",
        EventPattern={"source":["aws.s3"],"detail-type":["Object Created"],
                      "detail":{"bucket":{"name":[ref("Documents")]},
                                "object":{"key":[{"prefix":"inbox/"}]}}},
        Targets=[dict(Id="Reader",Arn=arn("Jobs"),
                      DeadLetterConfig={"Arn":arn("Undelivered")},
                      RetryPolicy=dict(MaximumRetryAttempts=3, MaximumEventAgeInSeconds=3600))])
    for name in ("Jobs","Undelivered"):
        grant = allow("sqs:SendMessage",arn(name))
        grant.update(Principal={"Service":"events.amazonaws.com"},
                     Condition={"ArnEquals":{"aws:SourceArn":arn("Arrivals")}})
        add(name+"Grant","SQS::QueuePolicy",Queues=[ref(name)],PolicyDocument=policy([grant]))
    add("Log","Logs::LogGroup",RetentionInDays=7)
    trust = dict(Effect="Allow",Principal={"Service":"lambda.amazonaws.com"},Action="sts:AssumeRole")
    grants = [
        allow(["sqs:ReceiveMessage","sqs:DeleteMessage","sqs:GetQueueAttributes"],arn("Jobs")),
        allow("s3:GetObjectVersion",sub("${Documents.Arn}/inbox/*")),
        allow(["s3:PutObject","s3:GetObject"],sub("${Documents.Arn}/reviews/*")),
        allow(["logs:CreateLogStream","logs:PutLogEvents"],arn("Log"))]
    add("Worker","IAM::Role",AssumeRolePolicyDocument=policy([trust]),
        Policies=[dict(PolicyName="Process",PolicyDocument=policy(grants))])
    add("Process","Lambda::Function",Runtime="python3.14",Handler="index.handler",
        Role=arn("Worker"),MemorySize=256,Timeout=20,
        LoggingConfig={"LogGroup":ref("Log")},Environment={"Variables":{"DOCUMENTS":ref("Documents")}},
        Code={"ZipFile":(HERE/"processor28.py").read_text(encoding="utf-8")})
    add("Poll","Lambda::EventSourceMapping",BatchSize=1,FunctionName=ref("Process"),
        EventSourceArn=arn("Jobs"),ScalingConfig={"MaximumConcurrency":2})
    for name in ("Failed","Undelivered"):
        add(name+"Alarm","CloudWatch::Alarm",Namespace="AWS/SQS",
            MetricName="ApproximateNumberOfMessagesVisible",Period=60,EvaluationPeriods=1,
            Statistic="Maximum",Threshold=1,ComparisonOperator="GreaterThanOrEqualToThreshold",
            TreatMissingData="notBreaching",Dimensions=[{"Name":"QueueName",
            "Value":{"Fn::GetAtt":[name,"QueueName"]}}])
    return {"AWSTemplateFormatVersion":"2010-09-09","Resources":resources,
            "Outputs":{"Bucket":{"Value":ref("Documents")},"WorkerLog":{"Value":ref("Log")}}}


if __name__ == "__main__":
    (HERE/"stack.json").write_text(json.dumps(build(),indent=2)+"\n",encoding="utf-8")
