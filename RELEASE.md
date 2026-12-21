# Amazon Seller MCP for India v1.0.0

Single-owner FastMCP server with 15 tools for Amazon.in. Includes dispatch deadlines, order summaries, physical stock comparison, listing previews and offline calculations. See the README for deployment and sample calls.

- Automated checks cover synthetic orders, failed API responses, staged changes and the human approval flow.
- Local demos use fabricated records. Run `python demo.py` after installing requirements.
- No seller credentials are needed in GitHub Actions. Test marketplace participation separately on your configured private host with `python smoke.py --live`.
- Live SP-API permissions and deployment behavior remain unverified. Validate your connection before relying on operational results. Keep listing approval disabled until you review the workflow.
