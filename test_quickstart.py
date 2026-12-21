"""Check the onboarding flow with synthetic inputs and no outbound traffic."""
import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from dotenv import dotenv_values
import quickstart as qs
from secret_check import suspicious


def example():
    return dict.fromkeys(qs.AMAZON, "DEMO")


class Setup(unittest.TestCase):
    def test_blank_template(self):
        path = qs.ROOT / ".env.example"
        template = dotenv_values(path, interpolate=False)
        self.assertEqual(set(template), set(qs.AMAZON + qs.HOST + ("LISTING_APPROVAL_KEY",)))
        self.assertFalse(any(template.values()))
        self.assertFalse(suspicious(path.name, path.read_bytes()))
        self.assertTrue(suspicious(".env", b""))

    def test_missing_and_whitespace(self):
        with self.assertRaisesRegex(SystemExit, "LWA_CLIENT_ID"):
            qs.configure({}, False)
        with self.assertRaisesRegex(SystemExit, "whitespace"):
            qs.configure(dict(example(), REFRESH_TOKEN=" demo"), False)

    def test_host(self):
        env = dict(example(), RENDER_EXTERNAL_URL="https://demo.example.org",
                   AUTH0_ISSUER="https://login.example.org/", AUTH0_AUDIENCE="demo",
                   AUTH0_USER_ID="demo")
        qs.configure(env, True)
        self.assertEqual(env["PUBLIC_URL"], env["RENDER_EXTERNAL_URL"])
        for bad in ["http://example.org", "https://example.org/mcp", "https://a@b"]:
            with self.assertRaises(SystemExit):
                qs.configure(dict(env, PUBLIC_URL=bad), True)

    def test_offline_default(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["quickstart.py"]), redirect_stdout(out), \
                patch("dotenv.load_dotenv") as load, patch("socket.socket.connect", side_effect=AssertionError):
            qs.main()
        load.assert_not_called()
        self.assertIn("DEMO", out.getvalue())

    def test_startup_check(self):
        for serving in (True, False):
            env = dict(example(), RENDER="true", RENDER_EXTERNAL_URL="https://demo.example.org",
                       AUTH0_ISSUER="https://login.example.org", AUTH0_AUDIENCE="demo", AUTH0_USER_ID="demo")
            fake = SimpleNamespace(amazon=AsyncMock(side_effect=ValueError("SP-API returned HTTP 403, private")),
                                   INDIA="IN", mcp=Mock())
            out = io.StringIO()
            with patch.dict(os.environ, env, clear=True), patch.dict(sys.modules, server=fake), \
                    patch.object(sys, "argv", ["quickstart.py", "--serve" if serving else "--check"]), \
                    redirect_stdout(out):
                if serving:
                    qs.main()
                    fake.mcp.run.assert_called_once()
                else:
                    with self.assertRaises(SystemExit):
                        qs.main()
                    fake.mcp.run.assert_not_called()
            fake.amazon.assert_awaited_once_with("/sellers/v1/marketplaceParticipations")
            self.assertIn("SPAPI_403", out.getvalue())
            self.assertNotIn("private", out.getvalue())


class Connection(unittest.IsolatedAsyncioTestCase):
    async def test_status(self):
        row = {"marketplace": {"id": "IN"}, "participation": {"isParticipating": True}}
        for rows, expected in [([row], "CONNECTED"), ([], "INDIA_MISSING"), ([{}], "CHECK_RESPONSE"),
                               ([dict(row, participation={"isParticipating": False})], "INACTIVE")]:
            self.assertEqual(await qs.participation(AsyncMock(return_value=rows), "IN"), expected)

    async def test_redaction(self):
        for exc, expected in [(ValueError("Amazon LWA token exchange failed (HTTP 401)."), "LWA_401"),
                              (RuntimeError("sensitive"), "CONNECTION_ERROR"), (TimeoutError(), "TIMEOUT")]:
            self.assertEqual(await qs.participation(AsyncMock(side_effect=exc), "IN"), expected)
