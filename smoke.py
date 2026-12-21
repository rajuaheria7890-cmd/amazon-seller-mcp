"""Smoke test with synthetic data by default. Live mode reads participation only."""
import argparse
import asyncio
import os
from unittest.mock import patch


async def check(live=False):
    if live:
        required = ("AUTH0_ISSUER", "AUTH0_AUDIENCE", "AUTH0_USER_ID", "PUBLIC_URL",
                    "LWA_CLIENT_ID", "LWA_CLIENT_SECRET", "REFRESH_TOKEN")
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise SystemExit("Missing host settings: " + ", ".join(missing))
    else:
        os.environ.update(AUTH0_ISSUER="https://login.example.org", AUTH0_AUDIENCE="demo",
                          AUTH0_USER_ID="demo", PUBLIC_URL="https://example.org")
    from fastmcp import Client
    import server
    async with Client(server.mcp) as client:
        names = {tool.name for tool in await client.list_tools()}
        if len(names) != 15 or not {"seller_marketplaces", "india_dispatch_watch",
                                    "india_stock_watch", "india_order_day"} <= names:
            raise SystemExit("Unexpected tool registry.")
        print("Registered 15 tools")
        if live:
            try:
                rows = await server.amazon("/sellers/v1/marketplaceParticipations")
                active = any(r["marketplace"]["id"] == server.INDIA and
                             r["participation"]["isParticipating"] for r in rows)
            except Exception:
                raise SystemExit("Marketplace read failed. Check host credentials and API access.") from None
            if not active:
                raise SystemExit("No active India participation confirmed.")
            print("Live Amazon.in participation confirmed")
        else:
            result = await client.call_tool("india_health_review", {"metrics": {"sample": [1, 20, 4]}})
            if result.data["sample"]["percent"] != 5:
                raise SystemExit("Unexpected metric.")
            with patch.object(server, "amazon", return_value=[]) as mock:
                await client.call_tool("india_daily_sales", {"day": "2025-01-02"})
                mock.assert_awaited_once()
            print("Offline MCP calls passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--offline", action="store_true")
    asyncio.run(check(parser.parse_args().live))
