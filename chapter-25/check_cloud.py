import json
import unittest
import cloud25 as cloud


class CloudTests(unittest.TestCase):
    def test_boundary(self):
        calls = []
        def handler(request):
            data = json.loads(request.content)
            self.assertNotIn("reserve fund",str(data))
            self.assertNotIn("thirty days",str(data))
            if request.url.path.endswith("responses"):
                self.assertFalse(data["store"])
            calls.append(request.url.path)
            return cloud.fixture(request)
        with cloud.api.connect(handler=handler) as client:
            self.assertRaises(ValueError,cloud.run,client,"restricted")
            for question in ["returns","loan","shipping"]:
                self.assertTrue(cloud.run(client,question)["citation"])
            self.assertIsNone(cloud.run(client,"unknown")["citation"])
        self.assertEqual(len(calls),6)

    def test_changed_text(self):
        def tamper(request):
            reply = cloud.fixture(request)
            if request.url.path.endswith("embeddings"):
                return reply
            bad = reply.json()
            bad["output"][0]["content"][0]["text"] = "Return within 30 days."
            return cloud.api.httpx2.Response(200,json=bad)
        with cloud.api.connect(handler=tamper) as client:
            self.assertIsNone(cloud.run(client,"returns")["citation"])

    def test_duplicate_index(self):
        def tamper(request):
            bad = cloud.fixture(request).json()
            bad["data"][0]["index"] = 0
            return cloud.api.httpx2.Response(200,json=bad)
        with cloud.api.connect(handler=tamper) as client:
            self.assertRaises(ValueError,cloud.run,client,"loan")


if __name__ == "__main__":
    unittest.main(verbosity=2)
