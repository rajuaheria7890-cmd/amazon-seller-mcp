"""Run a local sample, check your seller connection or start your own server."""
import argparse
import asyncio
import os
import re
import runpy
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
AMAZON = ("LWA_CLIENT_ID", "LWA_CLIENT_SECRET", "REFRESH_TOKEN", "AMAZON_SELLER_ID")
HOST = ("AUTH0_ISSUER", "AUTH0_AUDIENCE", "AUTH0_USER_ID", "PUBLIC_URL")


def configure(env, serve):
    if not env.get("PUBLIC_URL") and env.get("RENDER_EXTERNAL_URL"):
        env["PUBLIC_URL"] = env["RENDER_EXTERNAL_URL"]
    required = AMAZON + (HOST if serve else ())
    missing = [k for k in required if not env.get(k, "").strip()]
    if missing:
        raise SystemExit("Missing settings: " + ", ".join(missing) + ". See SETUP.md.")
    for key in required:
        if env[key] != env[key].strip():
            raise SystemExit("Remove surrounding whitespace from " + key)
    if not re.fullmatch(r"[A-Za-z0-9]+", env["AMAZON_SELLER_ID"]):
        raise SystemExit("Check AMAZON_SELLER_ID. Use your seller ID, not a marketplace ID or store name.")
    if serve:
        for key in ("AUTH0_ISSUER", "PUBLIC_URL"):
            try:
                url = urlsplit(env[key])
                valid = (url.scheme == "https" and url.hostname and url.username is None
                         and url.path in ("", "/") and not url.query and not url.fragment
                         and url.port != 0)
            except ValueError:
                valid = False
            if not valid:
                raise SystemExit("Use an HTTPS origin without a path for " + key)
    else:
        # The in-process marketplace check never starts a listener or uses Auth0.
        env.update(AUTH0_ISSUER="https://login.example.org", AUTH0_AUDIENCE="local",
                   AUTH0_USER_ID="local", PUBLIC_URL="https://example.org")


async def participation(read, india):
    try:
        rows = await asyncio.wait_for(read("/sellers/v1/marketplaceParticipations"), 60)
        if not isinstance(rows, list):
            return "CHECK_RESPONSE"
        for row in rows:
            if row["marketplace"]["id"] == india:
                return "CONNECTED" if row["participation"]["isParticipating"] is True else "INACTIVE"
        return "INDIA_MISSING"
    except TimeoutError:
        return "TIMEOUT"
    except ValueError as exc:
        # Only expose the stage and numeric status, never the raw exception or response.
        match = re.match(r"Amazon LWA token exchange failed \(HTTP (\d{3})\)", str(exc))
        if match:
            return "LWA_" + match[1]
        match = re.match(r"SP-API returned HTTP (\d{3})", str(exc))
        return "SPAPI_" + match[1] if match else "CHECK_RESPONSE"
    except (KeyError, TypeError):
        return "CHECK_RESPONSE"
    except Exception:
        return "CONNECTION_ERROR"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="Offline example, the default")
    mode.add_argument("--check", action="store_true", help="Read your India marketplace status once")
    mode.add_argument("--serve", action="store_true", help="Check on startup and run the secured HTTP server")
    args = parser.parse_args()
    if not (args.check or args.serve):
        print("DEMO  /  Sample orders only. No Amazon connection.")
        runpy.run_path(str(ROOT / "demo.py"), run_name="__main__")
        return
    if not os.getenv("RENDER"):
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env", override=False, interpolate=False)
    configure(os.environ, args.serve)
    import server
    status = asyncio.run(participation(server.amazon, server.INDIA))
    print("Amazon.in connection check:", status, "| See SETUP.md", flush=True)
    if args.serve:
        server.mcp.run(transport="streamable-http", host="0.0.0.0",
                       port=int(os.getenv("PORT", "8000")), path="/mcp", stateless_http=True)
    elif status != "CONNECTED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
