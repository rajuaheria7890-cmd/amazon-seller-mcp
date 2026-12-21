"""Synthetic seller checks, without network or credentials."""
import os
import unittest
from datetime import date, datetime
from unittest.mock import AsyncMock, patch

from operations import (IST, dispatch_rows, india_health_review, india_return_review,
                        india_settlement_contribution, pages, register_operations, stock_rows)


def order(status="UNSHIPPED", due=None):
    return {"orderId": "demo", "createdTime": "2025-01-01T18:30:00Z",
            "buyer": {"name": "PRIVATE"}, "programs": ["AMAZON_EASY_SHIP"],
            "associatedOrders": [{"associationType": "REPLACEMENT_ORIGINAL_ID"}],
            "orderItems": [{"product": {"sellerSku": "TEST"}, "quantityOrdered": 2}],
            "fulfillment": {"fulfillmentStatus": status, "shipByWindow": {"latestDateTime": due}}}


class Checks(unittest.TestCase):
    def test_deadlines(self):
        now = datetime(2025, 1, 2, tzinfo=IST)
        rows = dispatch_rows([order(due="2025-01-02T18:30:00Z"), order("SHIPPED"),
                              order("PARTIALLY_SHIPPED", "2025-01-01T18:30:00Z"),
                              order(due="2025-01-02T12:00:00")], now, 24)
        self.assertEqual([r["risk"] for r in rows], ["CHECK_DEADLINE", "DEADLINE_REACHED", "DUE_SOON"])
        self.assertTrue(rows[1]["replacement"] and rows[1]["easy_ship"])
        self.assertNotIn("PRIVATE", str(rows))

    def test_unverified(self):
        self.assertEqual(stock_rows([{"sku": "X"}], 2, {})[0]["flags"], ["CHECK_CHANNEL_OR_QUANTITY"])

    def test_health(self):
        result = india_health_review({"a": (0, 0, 1), "b": (1, 25, 4)})
        self.assertIsNone(result["a"]["above_or_at_limit"])
        self.assertTrue(result["b"]["above_or_at_limit"])
        with self.assertRaises(ValueError):
            india_health_review({"a": (2, 1, 5)})

    def test_returns(self):
        row = {"order_id": "X", "status": "pending_refund", "tracking": "Delivered"}
        result = india_return_review([row, dict(row, rma="2"), dict(row, status="closed")])
        self.assertEqual((result["pending_orders"], result["pending_requests"]), (1, 2))
        self.assertTrue(result["review"][0]["delivered"])
        self.assertEqual(result["other_status_rows"], 1)

    def test_contribution(self):
        self.assertEqual(india_settlement_contribution("120.10", "100", "5", "20", "0", "0", "0")
                         ["after_ads_inr"], "-4.90")
        with self.assertRaises(ValueError):
            india_settlement_contribution("120", "-1", "0", "0", "0", "0", "0")


class Reads(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.api = AsyncMock()
        self.tools = {}
        register_operations(self, self.api, "IN")

    def tool(self, annotations):
        self.assertTrue(annotations["readOnlyHint"])
        def wrap(fn):
            self.tools[fn.__name__] = fn
            return fn
        return wrap

    async def test_midnight(self):
        self.api.side_effect = [{"orders": [order("CANCELLED")], "pagination": {"nextToken": "next"}},
                                {"orders": [dict(order(), createdTime="2025-01-02T18:30:00Z")]}]
        result = await self.tools["india_order_day"](date(2025, 1, 2))
        self.assertEqual(result["orders"], 1)
        self.assertEqual(result["cancelled_orders"][0]["cancelled_by"], ["UNKNOWN"])
        self.assertEqual(self.api.await_args.args[1]["paginationToken"], "next")

    async def test_dispatch(self):
        self.api.return_value = {"orders": [order()]}
        result = await self.tools["india_dispatch_watch"]()
        self.assertEqual(result["counts"], {"CHECK_DEADLINE": 1})
        self.assertEqual(self.api.await_args.args[1]["fulfilledBy"], "MERCHANT")

    @patch.dict(os.environ, AMAZON_SELLER_ID="DEMO")
    async def test_stock(self):
        self.api.return_value = {"items": [{"sku": "X", "fulfillmentAvailability":
                                            [{"fulfillmentChannelCode": "DEFAULT", "quantity": 27}]}]}
        result = await self.tools["india_stock_watch"](physical={"X": 0})
        self.assertEqual(result["alerts"][0]["flags"], ["LISTED_ABOVE_PHYSICAL", "LOW_PHYSICAL"])

    async def test_incomplete(self):
        self.api.return_value = {"orders": [], "pagination": {"nextToken": "again"}}
        self.assertEqual(await pages(self.api, "/", {}, "orders", "token", 1), ([], False))
        with self.assertRaises(ValueError):
            await pages(self.api, "/", {}, "orders", "token")
