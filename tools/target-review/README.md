# Target Review — offline ad spend checker

Review keyword spend in an Indian Sponsored Products targeting export locally. Open TargetReview.html in a modern browser. The initial example is fictional. Choose a single campaign CSV and set your own INR threshold. Use Review only to narrow the list.

## Input

UTF-8 CSV with a header and one row per keyword and match type. Required columns are Keyword, Target match type, Total cost (INR), Purchases. State and Clicks are optional. Use nonnegative decimal INR values with up to two decimal places. Keep exports outside the project folder.

## Interpretation

A target enters review when spend reaches the threshold without a purchase or spend per attributed purchase exceeds the threshold. Campaign CPA uses total spend divided by total purchases. A dash means no CPA can be calculated or the input is missing. Paused rows still count toward historical spend. Repeated targets are included and flagged. Check export completeness, attribution delays, margins and returns before acting. The page cannot identify missing targets or change ads.

## Contributing

Run `node check.cjs` for the dependency-free logic checks. Optional browser checks require Python, Playwright and its Chromium binary. Run `python test.py`. Both accept local CSV paths as additional arguments. Keep all issue examples synthetic and never post customer data, credentials or seller reports.

Useful first contributions include support for dated comparisons, and accessible sorting. Include the expected result and a regression test. Discuss new export formats before implementing them.

## Try a sample

Save this example as a local CSV or use the built-in **Load demo** button. At a ₹25 threshold only the first keyword is flagged. The three rows together give ₹83 spend and ₹41.50 per purchase.

```csv
Keyword,Target match type,Clicks,Total cost (INR),Purchases,State
canvas tote,Exact,18,32,0,Enabled
cotton tote,Phrase,30,46,2,Enabled
blue tote,Exact,3,5,0,Paused
```

The app works offline, with no login or external scripts. Download the HTML file and open it in your browser. GitHub's source viewer only shows the code.

## License

Target Review is distributed under the [MIT License](../../LICENSE). The standalone HTML file includes the license notice.
