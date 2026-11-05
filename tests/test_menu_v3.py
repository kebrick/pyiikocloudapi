"""Тесты меню v3 / v2 adapter на фикстурах из live main.py (org TakeEat)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from pyiikocloudapi.menu_adapter import (
    external_menu_to_nomenclature,
    menu_v3_to_nomenclature,
)
from pyiikocloudapi.models import BaseMenuByIdV3Model

FIXTURES = Path(__file__).parent / "fixtures"
V3_PATH = FIXTURES / "menu_v3_by_id.json"
V2_SLIM_PATH = FIXTURES / "menu_v2_by_id_slim.json"

# Ожидания по live-снимку main.py (меню MobileApp / org 331dc584-…)
EXPECTED_V3_PRODUCTS_INDEX = 156
EXPECTED_V3_GROUPS = 17
EXPECTED_V3_MODIFIERS = 43
EXPECTED_V3_ITEMS = 156


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class MenuV3ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = _load(V3_PATH)
        cls.model = BaseMenuByIdV3Model.model_validate(cls.raw)

    def test_parse_counts(self):
        c = self.model.counts()
        self.assertEqual(c["products"], EXPECTED_V3_PRODUCTS_INDEX)
        self.assertEqual(c["items_groups"], EXPECTED_V3_GROUPS)
        self.assertEqual(c["items"], EXPECTED_V3_ITEMS)
        self.assertEqual(c["modifiers"], EXPECTED_V3_MODIFIERS)

    def test_enriched_items_join_product_index(self):
        items = list(self.model.iter_enriched_items())
        self.assertEqual(len(items), EXPECTED_V3_ITEMS)
        first = items[0]
        self.assertTrue(first.name)
        self.assertTrue(first.product_id)
        self.assertTrue(first.group_id)
        # join со справочником products[]
        self.assertTrue(first.sku)
        self.assertTrue(first.measure_unit)
        self.assertIsNotNone(first.default_price)

    def test_products_by_id(self):
        idx = self.model.products_by_id()
        self.assertEqual(len(idx), EXPECTED_V3_PRODUCTS_INDEX)
        sample_pid = next(iter(idx))
        self.assertIn(sample_pid, {i.product_id for i in self.model.iter_enriched_items()})


class MenuV3AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = _load(V3_PATH)

    def test_menu_v3_to_nomenclature_counts(self):
        n = menu_v3_to_nomenclature(self.raw)
        # витрина 156 + модификаторы (уникальные id)
        self.assertGreaterEqual(len(n.products), EXPECTED_V3_ITEMS)
        self.assertGreaterEqual(len(n.groups), EXPECTED_V3_GROUPS)
        self.assertTrue(any(p.name == "Набор Большой Тэйк" for p in n.products))
        priced = [p for p in n.products if p.size_prices and p.size_prices[0].price.current_price > 0]
        self.assertGreater(len(priced), 50)

    def test_external_menu_dispatches_v3(self):
        n = external_menu_to_nomenclature(self.raw)
        self.assertGreaterEqual(len(n.products), EXPECTED_V3_ITEMS)

    def test_model_roundtrip_adapter(self):
        model = BaseMenuByIdV3Model.model_validate(self.raw)
        n = external_menu_to_nomenclature(model)
        self.assertEqual(len(n.products), len(menu_v3_to_nomenclature(self.raw).products))

    def test_known_item_price(self):
        n = menu_v3_to_nomenclature(self.raw)
        big = next(p for p in n.products if p.name == "Набор Большой Тэйк")
        self.assertEqual(big.id, "b9c9cc23-8fc8-4dc4-81d1-89e6279cc555")
        self.assertEqual(big.code, "TakeEat0521")
        self.assertEqual(big.size_prices[0].price.current_price, 2879.0)


class MenuV2AdapterRegressionTests(unittest.TestCase):
    def test_v2_slim_still_works(self):
        raw = _load(V2_SLIM_PATH)
        n = external_menu_to_nomenclature(raw, organization_id="331dc584-2bed-4e56-b534-517af0603823")
        self.assertGreater(len(n.products), 0)
        self.assertGreater(len(n.groups), 0)


if __name__ == "__main__":
    unittest.main()
