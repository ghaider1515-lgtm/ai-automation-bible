"""Load both actual staged entry points with storage mocked before invocation."""
from base64 import b64encode
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock,patch
from stage29 import stage,HERE

with TemporaryDirectory() as directory:
    for platform in ("azure","google"):
        folder = Path(directory) / platform
        stage(platform,folder)
        sys.path.insert(0,str(folder))
    import main as google_run
    import function_app as azure_run


class CloudTests(unittest.TestCase):
    def test_equivalence(self):
        raw = (HERE/"sample.json").read_bytes()
        with patch.dict(os.environ,OUTPUT_BUCKET="book",OUTPUT_ACCOUNT="bookexample"), \
             patch.object(google_run.storage,"Client") as client, \
             patch.object(azure_run,"ManagedIdentityCredential"), \
             patch.object(azure_run,"BlobClient") as azure:
            response = google_run.app.test_client().post("/",json={
                "message":{"data":b64encode(raw).decode()}})
            self.assertEqual(response.status_code,204)
            azure_run.receive(azure_run.func.QueueMessage(body=raw))
            blob = client.return_value.bucket.return_value.blob
            self.assertEqual(blob.call_args.args[0],azure.call_args.args[2])
            write_g = blob.return_value.upload_from_string.call_args
            write_a = azure.return_value.__enter__.return_value.upload_blob.call_args
            self.assertEqual(write_g.args,write_a.args)
            self.assertEqual(write_g.kwargs["if_generation_match"],0)
            self.assertFalse(write_a.kwargs["overwrite"])

    def test_repeat(self):
        data = b"same"
        g = Mock()
        g.upload_from_string.side_effect = google_run.PreconditionFailed("repeat")
        g.download_as_bytes.return_value = data
        a = Mock()
        a.upload_blob.side_effect = azure_run.ResourceExistsError("repeat")
        a.download_blob.return_value.readall.return_value = data
        for module,blob in [(google_run,g),(azure_run,a)]:
            module.store(blob,data)
            self.assertRaises(ValueError,module.store,blob,b"conflict")

    def test_functions(self):
        fn, = azure_run.app.get_functions()
        self.assertEqual(fn.get_function_name(),"receive")
        self.assertIn("book-jobs",fn.get_function_json())


if __name__ == "__main__":
    unittest.main(verbosity=2)
