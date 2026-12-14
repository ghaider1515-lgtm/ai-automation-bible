"""Azure Queue trigger using a managed identity and private result container."""
import os
import re
import azure.functions as func
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobClient
from azure.core.exceptions import ResourceExistsError
from common29 import plan

app = func.FunctionApp()


def store(blob, data):
    try:
        blob.upload_blob(data,overwrite=False,timeout=8)
    except ResourceExistsError:
        old = blob.download_blob(offset=0,length=len(data)+1,timeout=8).readall()
        if old != data:
            raise ValueError("review conflict")


@app.queue_trigger(arg_name="item",queue_name="book-jobs",connection="Intake")
def receive(item: func.QueueMessage):
    key, data = plan(item.get_body())
    account = os.environ["OUTPUT_ACCOUNT"]
    if not re.fullmatch("[a-z0-9]{3,24}",account):
        raise ValueError("bad account")
    with ManagedIdentityCredential() as credential:
        with BlobClient(f"https://{account}.blob.core.windows.net", "drafts", key,
                        credential=credential,retry_total=0,connection_timeout=4,read_timeout=8) as blob:
            store(blob,data)
