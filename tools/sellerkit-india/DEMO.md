# SellerKit India Demo Guide

[Open the live demo](https://sellerkit-india.honeygoldfish4.chatgpt.site/) · [Screenshot gallery](assets/screenshots/) · [Download the sample Ads CSV](examples/sample-ads.csv) · [Back to SellerKit README](README.md)

SellerKit India is an independent toolkit for Amazon.in sellers, their teams, and anyone evaluating a catalogue. The calculator, ad-review, and copy tools work without a seller login. Enter your own fees, shipping and costs. The calculations and CSV parsing run in your browser tab; they do not fetch Seller Central data or edit listings, budgets, ads, or orders. Download anything you want to keep before refreshing. Screenshots and all numbers below are **synthetic**, not seller records.

![SellerKit India home with eight tool tabs](assets/screenshots/01-homepage.png)

## Quick start

1. Open [SellerKit India](https://sellerkit-india.honeygoldfish4.chatgpt.site/). You can also download the repository ZIP and open this folder’s `index.html` with its web assets beside it.
2. Begin with the built-in examples or the synthetic CSV. To use private figures later, enter them locally and keep exported files out of public issues and commits.
3. Read the calculation’s assumptions, then download the result where a CSV control is offered. Use the result as a review aid, not as a reason to change an account automatically.

## Walkthrough: one hypothetical insulated lunch bag

The example SKU sells for ₹499 with a ₹180 unit cost. Return and settlement inputs come from separate fictional views; do not merge them into a single unverified ledger. The stock history is a separate 30-day lookback for the example SKU.

### 1. Return Loss Calculator

Open [Return Loss](https://sellerkit-india.honeygoldfish4.chatgpt.site/#returns). Enter 5 customer returns at ₹90 each, 3 RTO parcels at ₹75 each, 1 customer return written off, no RTO write-offs, ₹180 unit cost, ₹50 reimbursements, and **100 total orders**.

- Return charges: 5 × ₹90 = ₹450. RTO charges: 3 × ₹75 = ₹225. The one write-off adds ₹180.
- Gross loss: ₹855. Net loss: ₹855 − ₹50 = **₹805**. That is ₹100.63 per affected parcel when rounded, or **₹8.05 per order** across all 100 orders.
- Click **Use allowance in Profit Calculator**. For a record, use **Download CSV**. Do not divide by eight to set the allowance for every order. Do not count the product as a write-off if it can be resold, or enter charges already accounted for elsewhere.

![Return Loss Calculator showing ₹805 net loss and ₹8.05 per order](assets/screenshots/04-return-loss.png)

### 2. Profit Calculator

In [Profit Calculator](https://sellerkit-india.honeygoldfish4.chatgpt.site/#profit), verify the transferred return allowance is ₹8.05. This synthetic example uses selling price ₹499, product ₹180, Amazon fees ₹62, shipping ₹55, packaging ₹12, current ads ₹30, and extra net tax ₹0. Enter **₹50** as desired profit per order.

- Non-ad cost: ₹180 + ₹62 + ₹55 + ₹12 + ₹8.05 = **₹317.05**. Pre-ad contribution: ₹499 − ₹317.05 = **₹181.95**.
- Estimated profit at ₹30 current ad spend: ₹181.95 − ₹30 = **₹151.95**. Break-even ACoS on this ₹499 basis: ₹181.95 ÷ ₹499 = **36.5%** rounded to one decimal.
- The target ad CPA ceiling is ₹181.95 − ₹50 = **₹131.95**, assuming one unit per ad purchase. The ceiling replaces the ₹30 current ad input; do not subtract that spend a second time. Click **Use target in Ads Analyser**.
- Use a sales base consistent with your attribution and settlement data before comparing platform ACoS. Check whether fee/shipping/tax lines overlap.

![Profit Calculator showing transferred allowance, break-even ACoS and ₹131.95 CPA ceiling](assets/screenshots/02-profit-calculator.png)

### 3. Ads Analyser

Open [Ads Analyser](https://sellerkit-india.honeygoldfish4.chatgpt.site/#ads). Verify **Target cost per purchase** is ₹131.95. Select the file picker and open the [synthetic targeting export](examples/sample-ads.csv). You can also use the built-in sample or download its template using **Sample CSV**.

- Report totals: **20 targets, 331 clicks, ₹1,044 spend, 17 attributed purchases and ₹6,783 attributed sales**. CPA is ₹1,044 ÷ 17 = **₹61.41**; ACoS is ₹1,044 ÷ ₹6,783 = **15.4%** to one decimal; ROAS is ₹6,783 ÷ ₹1,044 = **6.50×**. Across all zero-purchase rows, spend totals **₹536**.
- **Check spend:** three zero-purchase rows meet the ₹131.95 threshold: lunch bag for women (₹136), thermal lunch tote (₹134), and large lunch bag (₹146, paused). The three total ₹416. **Above goal:** lunch tote bag spent ₹145 for one purchase.
- Use **All targets** and **Download review** for the whole table (20 rows in the live test). With a filter selected, the download follows that filter. Include paused rows when reviewing historical spend, but do not mistake them for live delivery.
- Verify the reporting date, currency, match type and attribution window. These are ad targets, not actual shopper search queries; cumulative ad CPA is not a proof of profitability. Do not pause a target just because one or two clicks have not converted.

![Ads Analyser showing the imported 20-row synthetic report and aggregate results](assets/screenshots/03-ads-analyser.png)

[See the same report filtered to zero-purchase targets above the threshold](assets/screenshots/10-ads-review.png).

### 4. Inventory & Stock Planner

In [Stock Planner](https://sellerkit-india.honeygoldfish4.chatgpt.site/#stock), enter 20 physical units, 4 reserved, 60 units sold over 30 days, 5 days’ supplier lead time, 3 days’ safety stock, 7 days between reviews, no incoming units and ₹180 per unit.

- Free physical stock: 20 − 4 = **16 units**. Sales pace: 60 ÷ 30 = **2/day**, or **8 days of cover**.
- Reorder point: 2 × (5 + 3) = **16 units**. Target stock: 2 × (5 + 3 + 7) = **30 units**. Suggested reorder: 30 − 16 − 0 = **14 units**, requiring **₹2,520** at ₹180 each.
- Download the result for review. Count only timely, confirmed incoming stock. Check cash, supplier timing, order minimums, stockouts during the lookback and seasonality before purchasing; the tool does not order stock or change inventory.

![Stock Planner with 14 suggested units and ₹2,520 cash required](assets/screenshots/06-stock-planner.png)

### 5. Listing Quality Checker

In [Listing Checker](https://sellerkit-india.honeygoldfish4.chatgpt.site/#quality), paste a title, one bullet per line, description and optional comma-separated phrases. Try the title `Insulated Lunch Bag with Front Zip Pocket`; bullets `One insulated compartment for packed meals` and two identical `Waterproof construction` lines; description `A hand-carry lunch bag with one main compartment and a front zip pocket.`; phrases `insulated lunch bag, front zip pocket, office tiffin bag`.

The live checker reported a **41-character title**, **3 non-empty lines with duplicates**, **waterproof** as a claim to verify, and **office tiffin bag** as absent. Keep the valid feature, remove the duplicate and remove the waterproof claim unless verified. Do not add a missing phrase just to pass a text check. **Download review** exports the result; it is not Amazon policy validation or listing publication.

![Listing Quality Checker flags duplicate bullets, an unsupported claim to verify and a missing phrase](assets/screenshots/07-listing-checker.png)

## Three companion tools

### 6. Settlement Analyser

In [Settlement](https://sellerkit-india.honeygoldfish4.chatgpt.site/#settlement), use one closed period. Enter opening balance ₹0, sales credits ₹10,000, other credits ₹200, refunds ₹500, fees including shipping ₹1,600, other deductions ₹100, closing balance held ₹300 and transfer initiated ₹7,700. Enter optional bank credit ₹7,690.

- Expected payout: ₹0 + ₹10,000 + ₹200 − ₹500 − ₹1,600 − ₹100 − ₹300 = **₹7,700**. The initiated transfer matches it, a **₹0 difference**. Bank credit minus transfer is **−₹10**; reconcile the reference, posting date and any deductions.
- Use positive deductions and count each charge once; leave unverified bank credit blank. An initiated transfer is not proof of a deposit. Payout is not profit. Use **Download CSV** to keep the comparison.

![Settlement Analyser showing a matching transfer and ₹10 bank credit shortfall](assets/screenshots/05-settlement-analyser.png)

### 7. Listing Research

Open [Listing Research](https://sellerkit-india.honeygoldfish4.chatgpt.site/#research). Enter `10L insulated lunch bag, one main compartment, front zip pocket, ₹499 (synthetic example)` and `insulated lunch bag, office tiffin bag`. The live prompt updated and **Copy prompt** confirmed copying. Paste it into your chosen research assistant. It requests comparable prices, URLs, sizes, ratings and evidence limits, but does not perform a marketplace search itself. Verify dates, sources, variation fit and product claims before using the output.

![Listing Research generates a research-only prompt from the sample product and keywords](assets/screenshots/08-listing-research.png)

### 8. Seller MCP

Open [Seller MCP](https://sellerkit-india.honeygoldfish4.chatgpt.site/#mcp). Follow **Open GitHub** or the [setup guide](../../SETUP.md). For an offline demo, install the repository requirements and run `python quickstart.py` from the repository root. The website links to the separate project and shows setup instructions; it does not run the Python server or connect to an Amazon account. For live access, each seller needs their own deployment, credentials and authorization. Keep all credential values private.

![Seller MCP tab with repository, setup and offline demo instructions](assets/screenshots/09-seller-mcp.png)

## CSV checklist

- Import a UTF-8, comma-separated **INR targeting** file with one header row. The example uses `Keyword,Match type,Clicks,Total cost (INR),Purchases,State,Sales (INR)`. Sales, match type and state are optional in the analyser; include sales if you need ACoS and ROAS, and state to distinguish paused rows. Quote fields that contain commas. Keep counts whole and avoid double-importing overlapping windows.
- Use **Download CSV** on the quantitative calculators and **Download review** in Ads Analyser and Listing Checker. Select **All targets** if you want the complete imported table. Listing Research copies a prompt; Seller MCP links to documentation.
- Open exported data locally to confirm the headers, currency, row count and reporting period before sharing. Do not post real seller reports.

## FAQ

**Do I need Amazon Ads or an API key?** No for the browser tools or the synthetic offline MCP demo. Live MCP access is a separate installation with each seller’s own authorization.

**Does SellerKit look up my fees or reconcile my bank automatically?** No. Supply the figures and verify statements yourself. A matching transfer does not make inventory, tax, refund or bank records correct.

**Could a flagged keyword still be worth keeping?** Yes. Attribution delay, search relevance, traffic quality, inventory and unit economics matter. A flag is a starting point for review.

**Is the input saved online?** The tools process inputs in the current browser tab. Download before refreshing. The tool link shares the tool route, not the filled values.

**What was actually tested?** All eight tabs on the live site on 21 Dec 2026 IST. The two cross-tool transfers, the exact 20-row CSV import and export, a filtered Ads result, example settlement/stock calculations, listing copy flags, and prompt copying were exercised. The Seller MCP tab and links were inspected; no live Amazon API connection or seller writes were attempted. The current repository’s offline Node suite also passed 15/15 tests. Ten genuine desktop captures are provided at the browser’s available width. No mobile-emulated screenshot was generated; the browser controls did not expose a mobile viewport.
