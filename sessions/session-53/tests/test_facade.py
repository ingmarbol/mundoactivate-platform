import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.backends import LegacyCatalog, ModernCatalog
from app.facade import CatalogFacade, RolloutPolicy


class FacadeTests(unittest.TestCase):
    def setUp(self):
        self.legacy = LegacyCatalog()
        self.modern = ModernCatalog()

    def test_zero_percent_uses_legacy(self):
        facade = CatalogFacade(self.legacy, self.modern, RolloutPolicy(0))
        self.assertTrue(facade.get_item("tenant-a", "42").name.startswith("Legacy"))

    def test_one_hundred_percent_uses_modern(self):
        facade = CatalogFacade(self.legacy, self.modern, RolloutPolicy(100))
        self.assertTrue(facade.get_item("tenant-a", "42").name.startswith("Catalog"))

    def test_same_tenant_routes_deterministically(self):
        facade = CatalogFacade(self.legacy, self.modern, RolloutPolicy(50))
        first = facade.get_item("tenant-a", "42").name
        second = facade.get_item("tenant-a", "43").name
        self.assertEqual(first.startswith("Catalog"), second.startswith("Catalog"))

    def test_rollback_forces_legacy(self):
        facade = CatalogFacade(self.legacy, self.modern, RolloutPolicy(100))
        facade.rollback()
        self.assertTrue(facade.get_item("tenant-a", "42").name.startswith("Legacy"))

    def test_invalid_percentage_rejected(self):
        with self.assertRaises(ValueError):
            RolloutPolicy(101)


if __name__ == "__main__":
    unittest.main()
