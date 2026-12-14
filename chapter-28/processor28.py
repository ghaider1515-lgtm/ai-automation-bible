"""Only allow single, versioned synthetic intake events and immutable review records."""
from contextlib import closing
import hashlib
import json
import os
import re

TRAIN = [("repair","cracked screen replacement"), ("repair","broken battery repair"),
         ("delivery","late parcel tracking"), ("delivery","missing order delivery")]


def classify(text):
    tokens = set(re.findall("[a-z]+",text.lower()))
    def score(line):
        sample = set(line.split())
        return len(tokens & sample) / len(tokens | sample)
    ranks = sorted((score(line), label) for label, line in TRAIN)
    best, label = ranks[-1]
    if best < 0.4 or best == ranks[-2][0]:
        return "review"
    return label


# book-start identify
def identity(bucket, key, version):
    material = json.dumps(
        [bucket, key, version], separators=(",", ":")
    ).encode()
    digest = hashlib.sha256(material).hexdigest()
    return f"reviews/{digest}.json"
# book-end identify


def read_bytes(result):
    with closing(result["Body"]) as stream:
        body = stream.read(4097)
    if not 1 <= len(body) <= 4096 or result["ContentLength"] != len(body):
        raise ValueError("check object size")
    return body


def process(event, client, bucket):
    record, = event["Records"]
    message = json.loads(record["body"])
    if message["source"] != "aws.s3" or message["detail-type"] != "Object Created":
        raise ValueError("wrong event")
    detail = message["detail"]
    obj = detail["object"]
    key = obj["key"]
    version = obj["version-id"]
    if detail["bucket"]["name"] != bucket or not re.fullmatch(r"inbox/[A-Za-z0-9_-]{1,48}\.txt", key):
        raise ValueError("wrong location")
    if not isinstance(version, str) or not 1 <= len(version) <= 1024 or version == "null":
        raise ValueError("version required")
    raw = read_bytes(client.get_object(Bucket=bucket, Key=key, VersionId=version))
    text = raw.decode("utf-8").strip()
    if not text or not text.isprintable():
        raise ValueError("one line required")
    body = json.dumps({"route": classify(text), "review": True, "schema":1},
                      sort_keys=True).encode()
    output = identity(bucket,key,version)
    return save(client,bucket,output,body)


# book-start save
def save(client, bucket, output, body):
    try:
        client.put_object(Bucket=bucket, Key=output, Body=body,
                          ContentType="application/json",
                          IfNoneMatch="*")
        return "created"
    except client.exceptions.ClientError as exc:
        if exc.response["ResponseMetadata"]["HTTPStatusCode"] != 412:
            raise
        existing = client.get_object(Bucket=bucket, Key=output)
        if read_bytes(existing) != body:
            raise ValueError("conflicting result") from exc
        return "duplicate"
# book-end save


def handler(event, context):
    import boto3
    from botocore.config import Config
    config = Config(connect_timeout=2, read_timeout=3, retries={"total_max_attempts":1})
    client = boto3.client("s3",config=config)
    try:
        result = process(event,client,os.environ["DOCUMENTS"])
    except Exception:
        print("processing_failed")
        raise RuntimeError("check document job") from None
    print(result)
    return result
