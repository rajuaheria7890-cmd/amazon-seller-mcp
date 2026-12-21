# Compare two listing periods

This optional helper is local and offline. It reads a normalized CSV. It does not fetch listings or log into Amazon. Run commands from the skill folder.

## Try the fabricated example

```sh
python scripts/compare.py references/sample.txt
```

DEMO000001 gained 50 sessions, one unit and INR 250. Units per 100 sessions fell from 5 to 4, a drop of one percentage point. More shoppers arrived but the listing sold fewer units per visit. Check whether traffic sources or stock changed before proposing a rewrite. DEMO000002 has zero current sessions. DEMO000003 lacks a previous period and some current metrics.

## Prepare your private input

Choose two equal, non-overlapping windows and record dates separately. Use a child-item sales and traffic report for each. Select one row per child per period. Use total sessions, units ordered and ordered product sales in INR. Exclude parent rows, subtotals and unrelated columns.

Copy the exact [sample header](sample.txt). Use previous or current in the first column. Format numbers without currency symbols, thousands separators or formulas. Preserve confirmed zeros. Leave missing fields blank. Do not replace unknown metrics with zeros. Save UTF-8 CSV outside the repo.

```sh
python scripts/compare.py "/path/to/private-input.csv"
```

Output is JSON. Change means current minus previous. Rate changes use the unrounded values. Decimal strings show two places. A null means unavailable. The script cannot check source dates, marketplace scope or attribution. Review those manually before using the results.

## Report format

- Decision and confidence
- Sources, India observation date, reporting windows and limitations
- Comparable products and review themes with observed counts
- Child ASIN, traffic change, unit rate change, INR change and missing data
- Keyword, source, match overlap, intent and feature check
- Draft improvements and one measurable experiment for approval
