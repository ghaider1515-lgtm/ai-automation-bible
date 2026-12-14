"""Live SDK integration with a local child process. No network service."""
import asyncio
import unittest
from unittest.mock import AsyncMock
import desk_host as host


class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_revision_and_prices(self):
        for part, qty, usd in [("battery", 2, "37.00"), ("screen", 5, "245.00")]:
            result = await host.estimate("repair estimate", part, qty)
            self.assertEqual(result["revision"], "2026-07-28")
            self.assertEqual((result["parts_usd"], result["calls"]), (usd, 3))

    async def test_no_tool(self):
        self.assertEqual((await host.estimate("parcel tracking", "screen", 1))["calls"], 0)
        client = AsyncMock()
        for name, args in [("transfer", {}), ("catalog", {"part":"screen","path":"local"})]:
            with self.assertRaises(ValueError):
                await host.ask(client, name, args, 0)
        client.call_tool.assert_not_called()

    async def test_server(self):
        async with asyncio.timeout(12):
            async with host.Client(host.PROGRAM, mode=host.REVISION) as client:
                resource = await client.read_resource("bench://guide/units")
                self.assertIn("US cents", resource.contents[0].text)
                prompt = await client.get_prompt("review")
                self.assertIn("Flag", prompt.messages[0].content.text)
                for qty in [0, 6, True, "2"]:
                    result = await client.call_tool("subtotal", {"cents": 12, "count": qty})
                    self.assertTrue(result.is_error, qty)


if __name__ == "__main__":
    unittest.main(verbosity=2)
