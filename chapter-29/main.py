"""Cloud Run behind authenticated Pub/Sub push. Never allow public invocation."""
import os
from flask import Flask, request
from google.cloud import storage
from google.api_core.exceptions import PreconditionFailed
from common29 import plan, unwrap

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16384


def store(blob, data):
    try:
        blob.upload_from_string(data,content_type="application/json",
                                if_generation_match=0,timeout=8,retry=None)
    except PreconditionFailed:
        old = blob.download_as_bytes(start=0,end=len(data),timeout=8,retry=None)
        if old != data:
            raise ValueError("review conflict")


@app.post("/")
def receive():
    key, data = plan(unwrap(request.get_json()))
    blob = storage.Client().bucket(os.environ["OUTPUT_BUCKET"]).blob(key)
    store(blob, data)
    return "",204
