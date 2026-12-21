"""In-process transport and approval checks with synthetic responses only."""
import os
import secrets
import unittest
from unittest.mock import AsyncMock, patch
from urllib.parse import urlsplit

import httpx
from fastmcp import Client
from secret_check import suspicious

ORIGIN = "https://example.org"
SETTINGS = dict(AUTH0_USER_ID="demo", AUTH0_ISSUER="https://login.example.org",
                AUTH0_AUDIENCE="demo", PUBLIC_URL=ORIGIN, AMAZON_SELLER_ID="DEMO")

with patch.dict(os.environ, SETTINGS, clear=True):
    import server


class Secrets(unittest.TestCase):
    def test_tokens(self):
        for sample in [b"Atzr" + b"|" + b"x"*20, b"API_KEY=" + b"a"*32,
                       b"client_secret: " + b"x"*30, b"AKIA" + b"A"*16]:
            self.assertTrue(suspicious("demo.py", sample))

    def test_file_names(self):
        for name in ["tmp/.env.local", "credentials.json", "orders.csv", "auth.pem"]:
            self.assertTrue(suspicious(name, b""))

    def test_reference(self):
        self.assertFalse(suspicious("app.py", b'os.environ["REFRESH_TOKEN"]'))


class Transport(unittest.IsolatedAsyncioTestCase):
    async def test_lwa_failure(self):
        with patch.dict(os.environ, dict.fromkeys(["LWA_CLIENT_ID", "LWA_CLIENT_SECRET", "REFRESH_TOKEN"], "demo"), clear=True), \
                patch.object(httpx.AsyncClient, "post", return_value=httpx.Response(401, text="PRIVATE")), \
                patch.object(httpx.AsyncClient, "request") as send:
            with self.assertRaisesRegex(ValueError, "401") as ex:
                await server.amazon("/test")
            self.assertNotIn("PRIVATE", str(ex.exception))
            send.assert_not_awaited()

    async def test_api_error(self):
        with patch.dict(os.environ, dict.fromkeys(["LWA_CLIENT_ID", "LWA_CLIENT_SECRET", "REFRESH_TOKEN"], "demo"), clear=True), \
                patch.object(httpx.AsyncClient, "post", return_value=httpx.Response(200, json={"access_token": "demo"})), \
                patch.object(httpx.AsyncClient, "request", return_value=httpx.Response(429, text="PRIVATE")):
            with self.assertRaisesRegex(ValueError, "429") as ex:
                await server.amazon("/test")
            self.assertNotIn("PRIVATE", str(ex.exception))

    async def test_http_requires_auth(self):
        app = server.mcp.http_app(path="/mcp", stateless_http=True)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=ORIGIN) as client:
            response = await client.post("/mcp", json={})
            self.assertEqual(response.status_code, 401)


class Approvals(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.key = secrets.token_hex(20)
        self.enterContext(patch.dict(os.environ, {**SETTINGS, "LISTING_APPROVAL_KEY": self.key}, clear=True))
        self.item = {"summaries": [{"marketplaceId": server.INDIA, "productType": "BAG"}],
                     "attributes": {"fulfillment_availability": [
                         {"fulfillment_channel_code": "DEFAULT", "quantity": 3}]}}
        self.api = AsyncMock(side_effect=[self.item, {"status": "VALID"}, self.item, {"status": "ACCEPTED"}])
        from fastmcp import FastMCP
        mcp = FastMCP("Offline")
        server.register_listing_tools(mcp, self.api, server.INDIA)
        async with Client(mcp) as client:
            result = await client.call_tool("india_propose_stock_quantity", {"sku": "DEMO", "quantity": 2})
        self.url = urlsplit(result.data["approval_url"]).path
        app = mcp.http_app(path="/mcp", stateless_http=True)
        self.web = await self.enterAsyncContext(httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url=ORIGIN, headers={"origin": ORIGIN}))

    async def approve(self):
        return await self.web.post(self.url, data={"approval_key": self.key})

    async def test_preview(self):
        response = await self.web.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertNotIn(self.key, response.text)
        self.assertEqual(self.api.await_args.args[1]["mode"], "VALIDATION_PREVIEW")
        self.assertEqual(self.api.await_count, 2)

    async def test_wrong_key(self):
        response = await self.web.post(self.url, data={"approval_key": "wrong"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.api.await_count, 2)

    async def test_expired(self):
        with patch("listings.monotonic", return_value=float("inf")):
            self.assertEqual((await self.approve()).status_code, 404)
        self.assertEqual(self.api.await_count, 2)

    async def test_stale(self):
        self.item["attributes"]["fulfillment_availability"][0]["quantity"] = 1
        self.assertEqual((await self.approve()).status_code, 409)
        self.assertEqual(self.api.await_count, 3)

    async def test_single_submission(self):
        self.assertEqual((await self.approve()).status_code, 200)
        self.assertEqual(self.api.await_args.kwargs["method"], "PATCH")
        self.assertNotIn("mode", self.api.await_args.args[1])
        self.assertEqual((await self.approve()).status_code, 404)
        self.assertEqual(self.api.await_count, 4)
