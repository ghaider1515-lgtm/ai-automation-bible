"""Run the real SDK against a botocore stub with no account or network."""
from io import BytesIO
import json
from pathlib import Path
import secrets
import unittest
import boto3
from botocore.stub import Stubber
from botocore.exceptions import ClientError
from processor28 import process, identity

HERE = Path(__file__).resolve().parent
EVENT = json.loads((HERE/"event28.json").read_text())
BUCKET = "book-example"
SOURCE = {"Bucket":BUCKET,"Key":"inbox/A1.txt","VersionId":"v1"}
OUTPUT = {"Bucket":BUCKET,"Key":identity(BUCKET,"inbox/A1.txt","v1")}
EXPECTED = b'{"review": true, "route": "delivery", "schema": 1}'
PUT = dict(OUTPUT,Body=EXPECTED,ContentType="application/json",IfNoneMatch="*")


def received(data):
    return {"Body":BytesIO(data),"ContentLength":len(data)}


class CloudChecks(unittest.TestCase):
    def setUp(self):
        self.client = boto3.client("s3",region_name="us-east-1",
            aws_access_key_id=secrets.token_hex(10),aws_secret_access_key=secrets.token_hex(20),
            endpoint_url="https://fixture.invalid")
        self.stub = Stubber(self.client)
        self.stub.activate()
        self.addCleanup(self.stub.deactivate)
        self.addCleanup(self.stub.assert_no_pending_responses)
        self.stub.add_response("get_object",received((HERE/"letter.txt").read_bytes()),SOURCE)

    def test_new(self):
        self.stub.add_response("put_object",{},PUT)
        self.assertEqual(process(EVENT,self.client,BUCKET),"created")

    def test_repeat(self):
        self.stub.add_client_error("put_object","PreconditionFailed",http_status_code=412,expected_params=PUT)
        self.stub.add_response("get_object",received(EXPECTED),OUTPUT)
        self.assertEqual(process(EVENT,self.client,BUCKET),"duplicate")

    def test_mismatch(self):
        self.stub.add_client_error("put_object","PreconditionFailed",http_status_code=412,expected_params=PUT)
        self.stub.add_response("get_object",received(b"other"),OUTPUT)
        self.assertRaises(ValueError,process,EVENT,self.client,BUCKET)

    def test_transient(self):
        self.stub.add_client_error("put_object","ConditionalRequestConflict",http_status_code=409,
                                    expected_params=PUT)
        self.assertRaises(ClientError,process,EVENT,self.client,BUCKET)


if __name__ == "__main__":
    unittest.main(verbosity=2)
