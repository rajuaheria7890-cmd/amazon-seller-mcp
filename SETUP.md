# Set up your own Amazon.in Seller MCP

**One deployment serves one owner.** Each seller runs a separate copy. Keep your Amazon credentials on your computer or in your private hosting account. Never send them to the maintainer, post them in an issue or paste them into an AI chat.

[Try the demo](#1-try-the-demo) · [Check Amazon](#2-check-your-own-amazon-account) · [Deploy](#3-host-your-own-server) · [Fix a problem](#troubleshooting)

## 1. Try the demo

[Download the source ZIP](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `quickstart.py`. Install Python 3.11 or 3.12 first. The commands below use 3.12.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe quickstart.py
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python quickstart.py
```

Look for **DEMO**, two tables and an example contribution of **INR 45.00 after ads**. The examples use fabricated orders. The default command skips credentials and Amazon calls.

## 2. Check your own Amazon account

This step needs an authorized Amazon Selling Partner API application. Skip it if you only want the demo. Sellers deploying directly on Render can use the same four values in step 3 without making a local file.

| Setting | Where it comes from |
| --- | --- |
| `LWA_CLIENT_ID` | Login with Amazon client ID of your SP-API app |
| `LWA_CLIENT_SECRET` | Current client secret for that same app |
| `REFRESH_TOKEN` | Seller authorization for that app |
| `AMAZON_SELLER_ID` | Your own seller ID for listings |

See Amazon's [private app authorization guide](https://developer-docs.amazon/sp-api/docs/self-authorization) and [credential rotation guide](https://developer-docs.amazon/sp-api/docs/rotating-your-apps-lwa-credentials). Ads API credentials are unnecessary for this check.

Copy `.env.example` to `.env` beside `quickstart.py`. Use a private text editor to fill the four values inside the quotes. Keep the template blank. Existing shell variables take priority. Never commit your filled file.

**Windows PowerShell** — run the first command once, fill the new file, then run the second command.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe quickstart.py --check
```

**macOS or Linux** — create the file, fill it, then run the check.

```sh
(umask 077 && cp -n .env.example .env)
python quickstart.py --check
```

The check exchanges the refresh token and reads marketplace participation. **CONNECTED** means Amazon returned active India participation. Verify the seller ID, Orders access, Listings access and remote sign-in separately. The check makes no marketplace changes.

## 3. Host your own server

The hosted server uses Auth0. Prepare a tenant, an API using RS256 and a client for your MCP application. Use the callback URL your client provides. The access token must include the expected issuer, API audience and owner's subject. See [Auth0 API setup](https://auth0.com/docs/get-started/apis/api-settings).

| Additional setting | Value |
| --- | --- |
| `AUTH0_ISSUER` | Your Auth0 HTTPS tenant origin, for example `https://your-tenant.example.org` |
| `AUTH0_AUDIENCE` | The API identifier configured in Auth0 |
| `AUTH0_USER_ID` | The exact owner subject from the Auth0 user profile |

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/rajuaheria7890-cmd/amazon-seller-mcp)

1. Review the source. Use the button to open the Blueprint in your own Render workspace. Review the free web service and ensure the name is unique. Approve only the resources you intend to create.
2. Enter the seven settings above in Render's private fields. Render supplies the service URL automatically. Keep `LISTING_APPROVAL_KEY` unset to disable submission of live changes.
3. Look for **Amazon.in connection check** in the deployment logs. Each start runs one check. The service can be live even if Amazon authentication failed. Free instances may repeat the check after waking up.
4. Add your service URL with `/mcp` appended to your Streamable HTTP client. Authenticate as the configured owner with an Auth0 access token. Your Amazon keys stay on the host.
5. Ask your client to call `seller_marketplaces`, then `india_dispatch_watch` with a 24-hour window. Check the result against Seller Central. Leave edits disabled until you have reviewed the approval flow.

The Blueprint disables automatic code deploys. Review updates before deploying them. For another host, set `PUBLIC_URL` to the public HTTPS origin without `/mcp` and run `python quickstart.py --serve` behind HTTPS with one worker.

## Troubleshooting

| What you see | What to check |
| --- | --- |
| Missing settings | Verify spelling, file location and whether Windows added a .txt extension. In Render, use Environment. |
| LWA_400 or LWA_401 | Amazon login failed. Check that the current client ID and secret belong to the same app and the seller authorized it. Check for old environment overrides before replacing credentials. |
| SPAPI_401 or SPAPI_403 | Check app authorization, marketplace and role access for the requested API. |
| SPAPI_429 or LWA_429 | Wait before retrying. Avoid repeated restarts. |
| INDIA_MISSING or INACTIVE | Verify the seller account and Amazon.in participation in Seller Central. |
| TIMEOUT or CONNECTION_ERROR | Check host connectivity and retry later. |
| CHECK_RESPONSE | The response could not be interpreted. Report the code and software version only. |
| HTTP 401 from /mcp | Verify Auth0 issuer, audience, RS256 and owner subject. Opening the URL in an unsigned browser is insufficient. |
| CONNECTED but an individual tool fails | Check the seller ID and that specific API's permissions. |

For support, share the status code and Python version only. Keep tokens, account details, raw logs and order exports private.
