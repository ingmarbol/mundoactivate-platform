"""Backends simulados para el ejercicio Strangler Fig."""
from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogItem:
    item_id: str
    name: str
    description: str | None = None


class LegacyCatalog:
    def get_item(self, item_id: str) -> CatalogItem:
        return CatalogItem(item_id=item_id, name=f"Legacy item {item_id}")


class ModernCatalog:
    def get_item(self, item_id: str) -> CatalogItem:
        return CatalogItem(
            item_id=item_id,
            name=f"Catalog item {item_id}",
            description="Served by the extracted catalog service",
        )
