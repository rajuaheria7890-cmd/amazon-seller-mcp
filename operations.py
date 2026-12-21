"""Read-only operating checks for Amazon.in. No buyer fields are requested."""
import os
import re
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
ORDERS = "/orders/2026-01-01/orders"
OPEN = ("UNSHIPPED", "PARTIALLY_SHIPPED")


def timestamp(value):
    if not value:
        return None
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return instant.astimezone(IST) if instant.tzinfo else None
    except (AttributeError, ValueError):
        return None


async def pages(amazon, path, query, key, token_name, limit=5):
    rows, seen = [], set()
    for _ in range(limit):
        result = await amazon(path, query, unwrap=False)
        if not isinstance(result.get(key), list):
            raise ValueError("Missing result list. Check API permissions and response format.")
        rows.extend(result[key])
        token = (result.get("pagination") or {}).get("nextToken")
        if not token:
            return rows, True
        if token in seen:
            raise ValueError("Repeated pagination token. Retry a smaller window.")
        seen.add(token)
        query = {**query, token_name: token}
    return rows, False


def brief(order):
    if not (order.get("fulfillment") or {}).get("fulfillmentStatus"):
        raise ValueError("Missing fulfillment status. Check Orders API access.")
    return {
        "order_id": order["orderId"],
        "status": order["fulfillment"]["fulfillmentStatus"],
        "replacement": any(a.get("associationType") == "REPLACEMENT_ORIGINAL_ID"
                           for a in order.get("associatedOrders", [])),
        "items": [{"sku": item["product"].get("sellerSku"),
                   "ordered": item["quantityOrdered"]} for item in order["orderItems"]],
    }


def dispatch_rows(orders, now, lead):
    rows = []
    for order in orders:
        row = brief(order)
        if row["status"] not in OPEN:
            continue
        window = order["fulfillment"].get("shipByWindow") or {}
        due = timestamp(window.get("latestDateTime"))
        if due is None:
            risk = "CHECK_DEADLINE"
        elif due <= now:
            risk = "DEADLINE_REACHED"
        elif due <= now + timedelta(hours=lead):
            risk = "DUE_SOON"
        else:
            risk = "LATER"
        rows.append({**row, "ship_by_ist": due.isoformat() if due else None,
                     "risk": risk, "easy_ship": "AMAZON_EASY_SHIP" in order.get("programs", [])})
    return sorted(rows, key=lambda x: x["ship_by_ist"] or "")


def stock_rows(items, minimum, physical):
    alerts = []
    for item in items:
        sku = item["sku"]
        offers = [x for x in item.get("fulfillmentAvailability", [])
                  if x.get("fulfillmentChannelCode") == "DEFAULT"]
        qty = offers[0].get("quantity") if len(offers) == 1 else None
        counted = physical.get(sku)
        flags = []
        if qty is None:
            flags.append("CHECK_CHANNEL_OR_QUANTITY")
        else:
            if qty <= minimum:
                flags.append("LOW_LISTED")
            if counted is None:
                flags.append("PHYSICAL_UNVERIFIED")
            elif qty > counted:
                flags.append("LISTED_ABOVE_PHYSICAL")
        if counted is not None and counted <= minimum:
            flags.append("LOW_PHYSICAL")
        if flags:
            alerts.append({"sku": sku, "listed": qty, "physical": counted, "flags": flags})
    return alerts


def register_operations(mcp, amazon, marketplace):
    read = {"readOnlyHint": True, "destructiveHint": False}

    @mcp.tool(annotations=read)
    async def india_dispatch_watch(lead_hours: int = 24, lookback_days: int = 30) -> dict:
        """Check open merchant orders and replacements by IST ship deadline. No pickup scheduling."""
        if not 1 <= lead_hours <= 168 or not 1 <= lookback_days <= 90:
            raise ValueError("Use 1–168 lead hours and 1–90 lookback days.")
        now = datetime.now(IST)
        start = (now - timedelta(days=lookback_days)).isoformat()
        orders, complete = await pages(amazon, ORDERS, {
            "marketplaceIds": marketplace, "createdAfter": start,
            "fulfillmentStatuses": ",".join(OPEN), "fulfilledBy": "MERCHANT",
            "includedData": "FULFILLMENT", "maxResultsPerPage": 100,
        }, "orders", "paginationToken")
        rows = dispatch_rows(orders, now, lead_hours)
        return {"as_of_ist": now.isoformat(), "created_since": start, "complete": complete,
                "counts": dict(Counter(x["risk"] for x in rows)), "orders": rows}

    @mcp.tool(annotations=read)
    async def india_order_day(day: date) -> dict:
        """Count Amazon.in orders created on a completed IST day by current status, including cancellations."""
        start = datetime.combine(day, time.min, IST)
        end = start + timedelta(days=1)
        if end > datetime.now(IST) - timedelta(minutes=2):
            raise ValueError("Wait at least two minutes after the IST day ends.")
        orders, complete = await pages(amazon, ORDERS, {
            "marketplaceIds": marketplace, "createdAfter": start.isoformat(),
            "createdBefore": end.isoformat(), "includedData": "FULFILLMENT,CANCELLATION",
            "maxResultsPerPage": 100,
        }, "orders", "paginationToken")
        counts, cancelled, units = Counter(), [], 0
        for order in orders:
            created = timestamp(order["createdTime"])
            if not created:
                raise ValueError("Missing timezone in creation time.")
            if not start <= created < end:
                continue
            row = brief(order)
            counts[row["status"]] += 1
            units += sum(x["ordered"] for x in row["items"])
            if row["status"] == "CANCELLED":
                actors = {((i.get("cancellation") or {}).get("cancellationExecution") or {})
                          .get("cancelledBy") or "UNKNOWN" for i in order["orderItems"]}
                cancelled.append({**row, "cancelled_by": sorted(actors)})
        return {"created_day_ist": day.isoformat(), "complete": complete,
                "orders": sum(counts.values()), "gross_units_including_cancelled": units,
                "current_status": dict(counts), "cancelled_orders": cancelled}

    @mcp.tool(annotations=read)
    async def india_stock_watch(minimum: int = 2, physical: dict[str, int] | None = None) -> dict:
        """Compare DEFAULT offer quantities with optional actual sellable counts by SKU."""
        seller = os.getenv("AMAZON_SELLER_ID", "").strip()
        physical = physical or {}
        if not re.fullmatch("[A-Za-z0-9]+", seller):
            raise ValueError("Configure AMAZON_SELLER_ID.")
        if minimum < 0 or any(n < 0 for n in physical.values()):
            raise ValueError("Stock counts and minimum must be nonnegative.")
        items, complete = await pages(amazon, "/listings/2021-08-01/items/" + seller,
                                      {"marketplaceIds": marketplace, "pageSize": 20,
                                       "includedData": "fulfillmentAvailability"}, "items", "pageToken")
        return {"complete": complete, "checked": len(items),
                "unmatched_input": sorted(set(physical) - {i["sku"] for i in items}),
                "alerts": stock_rows(items, minimum, physical)}

    mcp.tool(annotations=read)(india_health_review)
    mcp.tool(annotations=read)(india_return_review)
    mcp.tool(annotations=read)(india_settlement_contribution)


def india_health_review(metrics: dict[str, tuple[int, int, float]]) -> dict:
    """Local only. For each lower-is-better metric supply [affected, total, exclusive target percent]."""
    results = {}
    for name, (bad, total, limit) in metrics.items():
        if not 0 <= bad <= total or not 0 < limit <= 100:
            raise ValueError("Check counts and target percentage.")
        results[name] = {"percent": round(100 * bad / total, 3) if total else None,
                         "target_under": limit, "above_or_at_limit":
                         Decimal(100 * bad) >= Decimal(str(limit)) * total if total else None}
    return results


def india_return_review(requests: list[dict[str, str]]) -> dict:
    """Local only. Group pending refund rows by order. Supply order_id, status, tracking, optional rma."""
    counts = Counter(x.get("order_id") for x in requests)
    pending = []
    for x in requests:
        if not x.get("order_id", "").strip() or not x.get("status", "").strip():
            raise ValueError("Missing order ID or status.")
        state = x["status"].strip().lower().replace("_", " ")
        if state != "pending refund":
            continue
        pending.append({"order_id": x["order_id"], "rma": x.get("rma"),
                        "tracking": x.get("tracking"),
                        "delivered": x.get("tracking", "").strip().lower() == "delivered",
                        "multiple_requests": counts[x["order_id"]] > 1})
    return {"pending_requests": len(pending), "pending_orders": len({x["order_id"] for x in pending}),
            "review": pending, "other_status_rows": len(requests) - len(pending)}


def india_settlement_contribution(net_payout: str, product_cost: str, packing: str,
                                  ads: str, returns: str, taxes: str, other: str) -> dict:
    """Local INR estimate. Use matched payout and only costs not yet deducted. Pass decimal strings."""
    fields = [net_payout, product_cost, packing, ads, returns, taxes, other]
    if any(not re.fullmatch(r"-?[0-9]{1,12}(?:[.][0-9]{1,2})?", v) for v in fields):
        raise ValueError("Use plain INR amounts with up to two decimal places.")
    net, cost, pack, spend, loss, tax, extra = map(Decimal, fields)
    if min(cost, pack, spend, loss, tax, extra) < 0:
        raise ValueError("Only payout may be negative.")
    before = net - cost - pack - loss - tax - extra
    return {"before_ads_inr": f"{before:.2f}", "after_ads_inr": f"{before - spend:.2f}"}
