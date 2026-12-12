"""台服每日晶體核心：數量確認。讀值取自 2026-12-12 的實際日誌。"""
import unittest

from agent.custom.recongition.CrystalCorePurchase import (
    UNIT_PRICE, parse_bought, parse_price, parse_quantity, quantity_confirmed)


class CrystalCorePurchaseTests(unittest.TestCase):
    def test_readings_from_log(self):
        self.assertEqual(parse_bought(["每日限購", "0/30"]), 0)
        self.assertEqual(parse_bought(["每日限購：.1/30"]), 1)
        self.assertEqual(parse_bought(["30/30"]), 30)
        self.assertIsNone(parse_bought(["31223", "31/30", "130/30"]))
        self.assertEqual(parse_price("140000購買"), 140000)
        self.assertIsNone(parse_price("140000"))
        self.assertIsNone(parse_quantity(["1", "X"]))

    def test_misread_31_never_buys(self):
        self.assertFalse(quantity_confirmed(0, parse_quantity(["31"]), UNIT_PRICE))

    def test_only_exact_remaining_is_accepted(self):
        for bought in range(31):
            for count in range(1, 31):
                self.assertEqual(quantity_confirmed(bought, count, count * UNIT_PRICE), count == 30 - bought)

    def test_missing_reading_or_full_never_buys(self):
        self.assertFalse(quantity_confirmed(None, 30, 30 * UNIT_PRICE))
        self.assertFalse(quantity_confirmed(0, 30, None))
        self.assertFalse(quantity_confirmed(30, 1, UNIT_PRICE))


if __name__ == "__main__":
    unittest.main()
