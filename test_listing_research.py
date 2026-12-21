import importlib.util
import io
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).parent / "skills" / "amazon-india-listing-research"
spec = importlib.util.spec_from_file_location("listing_compare", ROOT / "scripts" / "compare.py")
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
HEADER = ",".join(helper.FIELDS) + "\n"


class ListingResearch(unittest.TestCase):
    def test_example(self):
        with (ROOT / "references" / "sample.txt").open() as f:
            first, zero, partial = helper.compare(f)
        self.assertEqual(first["change"]["sales_inr"], Decimal(250))
        self.assertEqual(first["change"]["units_per_100_sessions"], -1)
        self.assertIsNone(zero["current"]["units_per_100_sessions"])
        self.assertEqual(partial["flags"], ["previous_missing", "current_partial"])
        self.assertIsNone(partial["change"]["sessions"])

    def test_zero_is_known(self):
        row = helper.compare(io.StringIO(HEADER + "current,demo000001,3,0,0"))[0]
        self.assertEqual(row["current"]["units_per_100_sessions"], 0)
        self.assertIsNone(row["previous"])

    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            helper.compare(io.StringIO(HEADER + "current,DEMO000001,2,1,5\ncurrent,demo000001,2,1,5"))

    def test_invalid(self):
        for line in ["", "current,BAD,2,1,9", "current,DEMO000001,-1,2,3",
                     "previous,DEMO000001,2,1,=2+2", "current,DEMO000001,3,2,4,5"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                helper.compare(io.StringIO(HEADER + line))
