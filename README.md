# Amazon Seller MCP for India

A single-owner FastMCP server for Amazon.in sellers. Inspect yesterday’s orders, check a SKU and prepare a listing correction with a separate human approval step. This is an independent project.

## SellerKit India · Free browser tools

[Open SellerKit India](https://sellerkit-india.honeygoldfish4.chatgpt.site/) · [Source, examples and tests](tools/sellerkit-india/)

Estimate profit and returns, review advertising CSVs, reconcile payouts, plan stock and check listing copy in your browser. Try the sample data without an Amazon login or API credentials.

[![SellerKit India browser toolkit preview](tools/sellerkit-india/assets/screenshots/01-homepage.png)](https://sellerkit-india.honeygoldfish4.chatgpt.site/)

[Live demo](https://sellerkit-india.honeygoldfish4.chatgpt.site/) · [View screenshots](tools/sellerkit-india/assets/screenshots/) · [Complete demo guide](tools/sellerkit-india/DEMO.md) · [Sample Ads CSV](tools/sellerkit-india/examples/sample-ads.csv)

**Eight tools:** Profit Calculator, Ads Analyser, Return Loss, Settlement Analyser, Stock Planner, Listing Quality Checker, Listing Research, and Seller MCP. Start with the sample workflow; input stays in your browser. If a tool is useful, try it with sample data or suggest a reproducible improvement in [GitHub Issues](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/issues).

## Start here

| I want to… | First step |
| --- | --- |
| See an example without credentials | [Run the offline demo](SETUP.md#1-try-the-demo) |
| Check my Amazon.in connection | [Set up my own credentials](SETUP.md#2-check-your-own-amazon-account) |
| Connect an MCP client | [Prepare Auth0 and deploy](SETUP.md#3-host-your-own-server) |
| Fix a login or permission error | [Look up the status code](SETUP.md#troubleshooting) |

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/rajuaheria7890-cmd/amazon-seller-mcp)

Each seller hosts a separate copy. The button opens setup in your Render workspace. You supply your own credentials and approve deployment. Live listing approvals are disabled by default.

## Amazon India Market & Listing Research

[Open the AI skill](skills/amazon-india-listing-research/SKILL.md) · [Try the offline comparison](skills/amazon-india-listing-research/references/guide.md)

Use this read-only workflow to compare Amazon.in products, identify keyword gaps and review traffic by child ASIN. Download the [repository ZIP](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/archive/refs/heads/main.zip) and copy the entire `skills/amazon-india-listing-research` folder into a compatible agent's skills directory. Alternatively, give your AI the instructions and sample files directly. Public browsing requires a client with web access. The sample needs no seller account.

> Compare five similar insulated lunch bags on Amazon.in. Separate sponsored placements, flag unsupported claims and suggest one listing experiment. Cite the products you actually checked.

> Review the two periods in my child ASIN report. Which product needs more traffic and which needs a clearer offer? Mark missing metrics and make no live changes.

## Preview the seller checks

![Dispatch demo with missing and upcoming ship deadlines](dispatch.svg)

![Stock demo with listed and physical counts](stock.svg)

These are terminal captures from synthetic examples. Run `python demo.py` after installation or regenerate the captures with `python demo.py --svg`.

## Review ad spend offline

[Target Review](tools/target-review/) is a standalone browser tool for INR Sponsored Products reports. [Download the HTML file](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/raw/refs/heads/main/tools/target-review/TargetReview.html) and open it locally to try the sample or inspect your CSV. No server setup or seller credentials are required.

## Try the offline checks first

Use Python 3.11 or 3.12 with the Asia/Kolkata time zone available.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python smoke.py --offline
python demo.py
```

The tests use synthetic inputs. They run without a seller account, credentials or network calls after installation.

## Protect credentials

Run `python secret_check.py` after staging files and before committing. In a fresh clone on Linux or macOS you can install a local guard with the commands below. If you already have a pre-commit hook, add the check to that hook instead.

```sh
hook=$(git rev-parse --git-path hooks/pre-commit)
test ! -e "$hook" && printf '%s\n' '#!/bin/sh' 'exec python secret_check.py' > "$hook" && chmod +x "$hook"
```

The check scans indexed file names and content for common token formats and sensitive exports. It can miss secrets. Review staged changes yourself. CI runs after upload. If a real key was committed, revoke it with the provider and replace it on the private host.

[GitHub Actions](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/actions/workflows/mcp.yml) runs the scanner, tests, demos and offline smoke check on Python 3.11 and 3.12. The workflow has read-only repository access.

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

Use `python quickstart.py --serve` for an automatic marketplace check on each startup. The original `python server.py` entry point skips that check and expects all settings in the host environment. Run behind HTTPS. The process binds to all interfaces. Restrict ingress to your intended deployment. Configure your MCP client with the /mcp endpoint and the matching Auth0 application. Use one worker because pending proposals are held in memory.

### Verify a configured host

Run `python smoke.py --live` inside your private hosting environment. It checks the in-process registry, exchanges the configured Amazon refresh token and reads marketplace participation. It prints no account records. This one check leaves remote Auth0 login, Orders and Listings permissions to be verified separately. Never pass secrets as command-line arguments.

## First session

1. Call `seller_marketplaces` to check the seller connection.
2. Call `india_daily_sales` with a completed India calendar date in YYYY-MM-DD format. This returns order metrics. It does not reconcile payouts.
3. Inspect listings with `india_search_listings` and `india_get_listing`. Use `india_fba_inventory` for FBA quantities.
4. Check a draft with `india_listing_requirements` and `india_validate_new_listing`. Validation sends data to Amazon without publishing the draft.

## Daily operations review

Run these checks on demand. They do not schedule alerts or modify orders, stock or refunds.

| Read-only Amazon check | Example | Interpretation |
| --- | --- | --- |
| `india_dispatch_watch` | `{"lead_hours":24,"lookback_days":30}` | Open merchant orders created in the window, including replacements. Check missing deadlines first. The deadline is the ship-by time in IST. Confirm pickup cutoffs separately. Quantities are originally ordered units. |
| `india_order_day` | `{"day":"2025-01-02"}` | Current status of orders created that IST day. Gross units include cancellations. Cancellation dates can differ from order dates. Use `india_daily_sales` for sales. |
| `india_stock_watch` | `{"minimum":2,"physical":{"DEMO":0}}` | Compare DEFAULT quantities with counted sellable units. Omitted counts remain unverified. Requires AMAZON_SELLER_ID. |

Orders require [Orders API access](https://developer-docs.amazon.com/sp-api/docs/orders-api-v2026-01-01-reference) and stock requires Listings Items access. Each check reads up to five pages. If `complete` is false, totals and SKU coverage are partial. Verify in Seller Central before acting.

### Calculations using supplied data only

- `india_health_review` accepts `{"metrics":{"example":[1,25,4]}}`. Supply affected orders, denominator and strict upper percentage threshold for the same reporting period. Use the targets shown in your account. A zero denominator returns an unknown rate.
- `india_return_review` accepts `{"requests":[{"order_id":"DEMO","status":"pending_refund","tracking":"Delivered","rma":"R1"}]}`. Normalize pending refund statuses to this format first. Other rows are counted separately. Verify physical receipt before any refund decision.
- `india_settlement_contribution` accepts `{"net_payout":"170","product_cost":"100","packing":"5","ads":"20","returns":"0","taxes":"0","other":"0"}`. Match amounts to the same orders in INR. Exclude costs already deducted from payout. For a meaningful before-ads figure, start with payout before ad deductions and enter all matched ad spend separately.

Keep customer details, credentials and actual exports out of public issues and commits.

## Operations that can affect live inventory

The tools `india_propose_listing_edits` and `india_propose_stock_quantity` stage proposals. Review the SKU, current values and proposed changes before using the approval page. Approval can write to Amazon. Proposals expire after 15 minutes or on restart. Price changes are outside the editable attribute set.

## Contributions

Add a synthetic regression test with any behavior change. Report the Python version, expected result and a minimal example with fabricated identifiers. Never attach a real seller report. Live marketplace operations are outside the offline test suite.

## License

Amazon Seller MCP, SellerKit India and Target Review are distributed under the [MIT License](LICENSE).
