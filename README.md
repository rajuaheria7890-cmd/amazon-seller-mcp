# Amazon Seller MCP for India

A single-owner FastMCP server for Amazon.in sellers. Inspect yesterday’s orders, check a SKU and prepare a listing correction with a separate human approval step. This is an independent project.

## Review ad spend offline

[Target Review](tools/target-review/) is a standalone browser tool for INR Sponsored Products reports. [Download the HTML file](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/raw/refs/heads/main/tools/target-review/TargetReview.html) and open it locally to try the sample or inspect your CSV. No server setup or seller credentials are required.

## Try the offline checks first

Use Python 3.11 or 3.12 with the Asia/Kolkata time zone available.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v test_listing_inputs
```

The tests use synthetic inputs. They run without a seller account, credentials or network calls after installation.

## Configure a private deployment

Set these variables through the host’s secret manager. Keep credentials, real exports, approval URLs and customer details out of commits, logs and issue reports.

| Variables | Purpose |
| --- | --- |
| AUTH0_ISSUER, AUTH0_AUDIENCE, AUTH0_USER_ID | Auth0 issuer URL, API audience and the single permitted owner subject |
| PUBLIC_URL | HTTPS origin of the service without the MCP path |
| LWA_CLIENT_ID, LWA_CLIENT_SECRET, REFRESH_TOKEN | Login with Amazon credentials for your authorized SP-API application |
| AMAZON_SELLER_ID | Seller ID for listing operations |
| LISTING_APPROVAL_KEY | Separate random 32–256 character ASCII secret for approvals. Leave unset to prevent approval of edits. |
| PORT | Optional HTTP port, defaults to 8000 |

Run `python server.py` behind HTTPS. The process binds to all interfaces. Restrict ingress to your intended deployment. Configure your MCP client with the /mcp endpoint and the matching Auth0 application. Use one worker because pending proposals are held in memory.

## First session

1. Call `seller_marketplaces` to check the seller connection.
2. Call `india_daily_sales` with a completed India calendar date in YYYY-MM-DD format. This returns order metrics. It does not reconcile payouts.
3. Inspect listings with `india_search_listings` and `india_get_listing`. Use `india_fba_inventory` for FBA quantities.
4. Check a draft with `india_listing_requirements` and `india_validate_new_listing`. Validation sends data to Amazon without publishing the draft.

## Operations that can affect live inventory

The tools `india_propose_listing_edits` and `india_propose_stock_quantity` stage proposals. Review the SKU, current values and proposed changes before using the approval page. Approval can write to Amazon. Proposals expire after 15 minutes or on restart. Price changes are outside the editable attribute set.

## Contributions

Add a synthetic regression test with any behavior change. Report the Python version, expected result and a minimal example with fabricated identifiers. Never attach a real seller report. Live marketplace operations are outside the offline test suite.

## License

Amazon Seller MCP and Target Review are distributed under the [MIT License](LICENSE).
