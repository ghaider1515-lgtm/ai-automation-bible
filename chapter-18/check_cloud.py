"""Exercise SDK serialization and response parsing with the network replaced."""
import io
import json
import os
from pathlib import Path
import secrets
import tempfile
from types import SimpleNamespace as Object
import unittest
from unittest.mock import patch

from huggingface_hub import InferenceClient
from PIL import Image
import cloud


class CloudTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"HF_TOKEN": "hf_" + secrets.token_hex(20)})
        env.start()
        self.addCleanup(env.stop)

    def test_chat(self):
        raw = {"model":"example","id":"demo","created":0,"object":"chat.completion",
               "choices":[{"index":0,"finish_reason":"stop",
                           "message":{"role":"assistant","content":"Inspection pending."}}]}
        with patch.object(InferenceClient, "_inner_post",
                          return_value=json.dumps(raw).encode()) as send:
            result = cloud.draft(cloud.connect("chat",True))
            self.assertIsNone(result["tokens"])
            self.assertIn("pending", result["draft"])
            request = send.call_args.args[0]
            self.assertEqual(request.url, "https://router.huggingface.co/v1/chat/completions")
            self.assertEqual(request.json["model"],cloud.SETTINGS["chat"])

    def test_image(self):
        mapping = Object(provider_id="fal-ai/flux/dev", adapter_weights_path=None)
        source = io.BytesIO()
        Image.new("RGB",(512,512),"black").save(source,format="PNG")
        prefix = "huggingface_hub.inference._providers."
        with patch(prefix+"_common.TaskProviderHelper._prepare_mapping_info",
                   return_value=mapping), patch(prefix+"fal_ai.get_session") as session, \
                patch.object(InferenceClient,"_inner_post",
                             return_value=b'{"images":[{"url":"https://example.invalid/test"}]}') as send:
            session.return_value.get.return_value.content = source.getvalue()
            out = cloud.render(cloud.connect("image",True))
            self.assertEqual(Image.open(io.BytesIO(out)).size,(512,512))
            req = send.call_args.args[0]
            self.assertTrue(req.url.startswith("https://router.huggingface.co/"))
            self.assertEqual(req.json["image_size"],{"width":512,"height":512})

    def test_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "file.png"
            cloud.save(cloud.Fixture(), path)
            self.assertRaises(FileExistsError, cloud.save, cloud.Fixture(), path)
            with Image.open(path) as image:
                self.assertEqual(image.size, (64,64))
                self.assertEqual(image.format, "PNG")

    def test_wrong_dimensions(self):
        client = Object(text_to_image=lambda *a,**k: Image.new("RGB",(1025,12)))
        self.assertRaises(ValueError, cloud.render, client)


if __name__ == "__main__":
    unittest.main(verbosity=2)
