# SellerKit India

[Open the free website](https://sellerkit-india.honeygoldfish4.chatgpt.site/) · [Try the ads demo](https://sellerkit-india.honeygoldfish4.chatgpt.site/#ads)

Use the hosted version or download the repository ZIP, extract it and open this folder’s `index.html` with all four web files together. No installation, seller login or API keys are needed. GitHub displays the source. The public website is hosted separately.

[![SellerKit India homepage preview](assets/screenshots/01-homepage.png)](https://sellerkit-india.honeygoldfish4.chatgpt.site/)

[Live demo](https://sellerkit-india.honeygoldfish4.chatgpt.site/) · [View screenshots](assets/screenshots/) · [Complete demo guide](DEMO.md) · [Sample Ads CSV](examples/sample-ads.csv)

## Explore all eight tools

- [Profit Calculator](https://sellerkit-india.honeygoldfish4.chatgpt.site/#profit) — Estimate margin, break-even ACoS and an advertising CPA ceiling.
- [Ads Analyser](https://sellerkit-india.honeygoldfish4.chatgpt.site/#ads) — Review INR targeting CSVs using a per-purchase goal.
- [Return Loss Calculator](https://sellerkit-india.honeygoldfish4.chatgpt.site/#returns) — Separate customer returns from return to origin (RTO).
- [Settlement Analyser](https://sellerkit-india.honeygoldfish4.chatgpt.site/#settlement) — Compare an expected payout, initiated transfer and optional bank credit.
- [Inventory & Stock Planner](https://sellerkit-india.honeygoldfish4.chatgpt.site/#stock) — Estimate stock cover, reorder point, order quantity and cash needed.
- [Listing Quality Checker](https://sellerkit-india.honeygoldfish4.chatgpt.site/#quality) — Flag repeat copy, missing phrases and claims that need evidence.
- [Listing Research](https://sellerkit-india.honeygoldfish4.chatgpt.site/#research) — Generate a research brief to run with an assistant.
- [Seller MCP](https://sellerkit-india.honeygoldfish4.chatgpt.site/#mcp) — Find the source, independent setup guide and offline demo.

**Quick start:** Open the live demo and use the included sample values. For a repeatable Ads test, download the sample CSV and import it into Ads Analyser. The [demo guide](DEMO.md) walks through the return allowance, profit-based CPA target, targeting review, stock and copy checks.

Try the tools with synthetic data, file a reproducible bug, or suggest an improvement in [GitHub Issues](https://github.com/rajuaheria7890-cmd/amazon-seller-mcp/issues). Keep seller accounts, reports and credentials out of public examples.

## Try a complete workflow

1. Open Return Loss. The example deducts ₹50 in reimbursements from ₹855 in charges and write-offs. Spread the ₹805 net loss across 100 orders and transfer ₹8.05 per order to Profit Calculator.
2. Replace the example values with your own settlement costs. With the transferred allowance and remaining defaults, a ₹50 profit goal leaves ₹131.95 for advertising per one-unit purchase.
3. Send that target to Ads Analyser. Use sample data or import a UTF-8 INR CSV with Keyword, Clicks, Spend and Purchases. Include Sales for ACoS and ROAS. Use a consistent, completed attribution window. Check flagged rows before acting.
4. Listing Research generates a prompt. Seller MCP links to the separate [setup guide](../../SETUP.md). Neither changes your Amazon account.

Inputs stay in the browser tab. Download results before refreshing. Never post real seller reports or credentials in issues. Share the hosted link for online use.

## Three additional checks

- [Settlement Analyser](https://sellerkit-india.honeygoldfish4.chatgpt.site/#settlement) compares a closed period’s expected payout with the initiated transfer and optional bank credit. Use positive deductions and count each charge once.
- [Stock Planner](https://sellerkit-india.honeygoldfish4.chatgpt.site/#stock) estimates stock cover, reorder point and purchase cost from recent sales. Verify current physical inventory before listing or ordering.
- [Listing Quality Checker](https://sellerkit-india.honeygoldfish4.chatgpt.site/#quality) flags repeated bullets, missing phrases and selected claims for manual review. It cannot certify compliance.

Each tool uses manual inputs and exports a CSV.

## Run the offline checks

From the repository root with Node.js 20 or later, run `node --test tools/sellerkit-india/sellerkit.test.cjs`. The tests use synthetic inputs and require no packages or network access.

The site is independent of Amazon. Fees and taxes are user inputs. Results are estimates. [MIT license](../../LICENSE).
