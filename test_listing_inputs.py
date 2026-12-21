"""Offline checks for the Amazon.in listing input contract."""
import unittest

from listings import validate_attributes

MARKET = "A21TJRUUN4KGV"


class ListingInputs(unittest.TestCase):
    def test_title(self):
        validate_attributes({"item_name": [{"value": "Canvas tote", "marketplace_id": MARKET}]}, MARKET)

    def test_wrong_marketplace(self):
        with self.assertRaises(ValueError):
            validate_attributes({"color": [{"value": "Blue", "marketplace_id": "OTHER"}]}, MARKET)

    def test_malformed_values(self):
        for value in ([], [1], "Green", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_attributes({"color": value}, MARKET)

    def test_price_outside_scope(self):
        for change in ({"purchasable_offer": [{}]}, {"size": [{"price": 123}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_attributes(change, MARKET)

    def test_oversized_draft(self):
        with self.assertRaises(ValueError):
            validate_attributes({"product_description": [{"value": "a" * 16001}]}, MARKET)


if __name__ == "__main__":
    unittest.main()
