"""Facade con rollout determinista y kill switch."""
from dataclasses import dataclass
from typing import Protocol

from .backends import CatalogItem


class CatalogBackend(Protocol):
    def get_item(self, item_id: str) -> CatalogItem: ...


@dataclass
class RolloutPolicy:
    percentage: int = 0
    enabled: bool = True

    def __post_init__(self) -> None:
        if not 0 <= self.percentage <= 100:
            raise ValueError("percentage must be between 0 and 100")


class CatalogFacade:
    def __init__(self, legacy: CatalogBackend, modern: CatalogBackend,
                 policy: RolloutPolicy) -> None:
        self.legacy = legacy
        self.modern = modern
        self.policy = policy

    @staticmethod
    def _bucket(tenant_id: str) -> int:
        # Hash estable entre procesos: no usar hash() de Python, que se randomiza.
        value = sum((index + 1) * ord(char) for index, char in enumerate(tenant_id))
        return value % 100

    def get_item(self, tenant_id: str, item_id: str) -> CatalogItem:
        if not self.policy.enabled or self._bucket(tenant_id) >= self.policy.percentage:
            return self.legacy.get_item(item_id)
        return self.modern.get_item(item_id)

    def rollback(self) -> None:
        """Kill switch: dirige el 100% del tráfico al backend legacy."""
        self.policy.percentage = 0
        self.policy.enabled = False
