"""Учебный склад: приход, расход и остаток.

Состояние изолировано в экземпляре Warehouse, а проверка и списание
выполняются под одной блокировкой, чтобы две потоковые операции не
смогли списать больше, чем есть на складе.
"""

from threading import RLock


class Warehouse:
    def __init__(self) -> None:
        self._stock: dict[str, int] = {}
        self._known: set[str] = set()
        self._lock = RLock()

    @staticmethod
    def _validate_item(item: str) -> str:
        name = " ".join(item.split())
        if not name:
            raise ValueError("item must not be empty")
        return name

    @staticmethod
    def _validate_qty(qty: int) -> int:
        if not isinstance(qty, int) or isinstance(qty, bool):
            raise TypeError("qty must be an integer")
        if qty <= 0:
            raise ValueError("qty must be > 0")
        return qty

    def receive(self, item: str, qty: int) -> int:
        """Приход: увеличить остаток и вернуть новое значение."""
        name = self._validate_item(item)
        amount = self._validate_qty(qty)
        with self._lock:
            self._stock[name] = self._stock.get(name, 0) + amount
            self._known.add(name)
            return self._stock[name]

    def issue(self, item: str, qty: int) -> int:
        """Расход: списать со склада, не допуская отрицательного остатка."""
        name = self._validate_item(item)
        amount = self._validate_qty(qty)
        with self._lock:
            if name not in self._known:
                raise KeyError(f"item not in stock: {name}")
            current = self._stock.get(name, 0)
            if current < amount:
                raise ValueError(f"not enough {name}: {current} < {amount}")
            self._stock[name] = current - amount
            return self._stock[name]

    def balance(self, item: str) -> int:
        """Остаток по товару; для неизвестного товара — 0."""
        name = self._validate_item(item)
        with self._lock:
            return self._stock.get(name, 0)

    def items(self) -> dict[str, int]:
        """Снимок остатков; изменение словаря не влияет на склад."""
        with self._lock:
            return dict(self._stock)
