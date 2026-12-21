"""Reproducible terminal examples. No account, credentials or network required."""
import sys
from datetime import datetime
from rich.console import Console
from rich.table import Table
from operations import IST, dispatch_rows, stock_rows, india_settlement_contribution


def show(title, columns, rows, name):
    console = Console(record=True, width=82)
    table = Table(title=title, title_style="bold cyan", header_style="bold green",
                  expand=True, padding=(0, 1), show_lines=True)
    for column in columns:
        table.add_column(column)
    for row in rows:
        table.add_row(*row)
    console.print(table)
    if "--svg" in sys.argv:
        console.save_svg(name + ".svg", title="Amazon Seller MCP   /   Synthetic demo", unique_id=name)


if __name__ == "__main__":
    now = datetime(2025, 1, 2, 10, tzinfo=IST)
    orders = [{"orderId": "DEMO-" + str(i), "orderItems": [
        {"product": {"sellerSku": sku}, "quantityOrdered": 1}],
        "fulfillment": {"fulfillmentStatus": "UNSHIPPED", "shipByWindow": {"latestDateTime": due}}}
        for i, (sku, due) in enumerate([("TOTE", None), ("BAG", "2025-01-02T10:30:00Z"),
                                        ("CASE", "2025-01-04T11:30:00Z")], 1)]
    alerts = dispatch_rows(orders, now, 24)
    show("Dispatch review   /   02 Jan 2025, 10 AM IST", ["Order", "SKU", "Ship by (IST)", "Review"],
         [(r["order_id"], r["items"][0]["sku"], (r["ship_by_ist"] or "Unknown")[:16].replace("T", " "),
           r["risk"].replace("_", " ")) for r in alerts], "dispatch")
    items = [{"sku": sku, "fulfillmentAvailability": [{"fulfillmentChannelCode": "DEFAULT", "quantity": qty}]}
             for sku, qty in [("TOTE", 5), ("BAG", 1), ("CASE", 8)]]
    show("Stock review   /   Alert level 2 units", ["SKU", "Listed", "Physical", "Review"],
         [(r["sku"], str(r["listed"]), str(r["physical"]) if r["physical"] is not None else "?",
           " + ".join(r["flags"]).replace("_", " ")) for r in stock_rows(items, 2, {"TOTE": 0, "BAG": 3})],
         "stock")
    print("Example INR contribution", india_settlement_contribution("170", "100", "5", "20", "0", "0", "0"))
