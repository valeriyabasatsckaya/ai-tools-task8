from concurrent.futures import ThreadPoolExecutor

import pytest

from warehouse import Warehouse


def test_receive_increases_balance_and_returns_it():
    warehouse = Warehouse()
    assert warehouse.receive("болты", 10) == 10
    assert warehouse.balance("болты") == 10


def test_several_receipts_accumulate():
    warehouse = Warehouse()
    warehouse.receive("болты", 10)
    warehouse.receive("болты", 5)
    assert warehouse.balance("болты") == 15


def test_issue_reduces_balance_and_returns_it():
    warehouse = Warehouse()
    warehouse.receive("болты", 10)
    assert warehouse.issue("болты", 4) == 6
    assert warehouse.balance("болты") == 6


def test_issue_more_than_stock_raises_and_keeps_balance():
    warehouse = Warehouse()
    warehouse.receive("болты", 3)
    with pytest.raises(ValueError, match="not enough болты: 3 < 5"):
        warehouse.issue("болты", 5)
    assert warehouse.balance("болты") == 3


def test_issue_unknown_item_raises_key_error():
    warehouse = Warehouse()
    with pytest.raises(KeyError, match="item not in stock: гайки"):
        warehouse.issue("гайки", 1)


def test_balance_of_unknown_item_is_zero():
    assert Warehouse().balance("гайки") == 0


def test_depleted_item_is_known_but_insufficient():
    warehouse = Warehouse()
    warehouse.receive("болты", 2)
    warehouse.issue("болты", 2)
    with pytest.raises(ValueError, match="not enough болты: 0 < 1"):
        warehouse.issue("болты", 1)


@pytest.mark.parametrize("bad_qty", [0, -1, -100])
def test_non_positive_qty_is_rejected(bad_qty):
    warehouse = Warehouse()
    with pytest.raises(ValueError, match="qty must be > 0"):
        warehouse.receive("болты", bad_qty)
    with pytest.raises(ValueError, match="qty must be > 0"):
        warehouse.issue("болты", bad_qty)


@pytest.mark.parametrize("bad_qty", [1.5, "3", True])
def test_non_integer_qty_is_rejected(bad_qty):
    warehouse = Warehouse()
    with pytest.raises(TypeError, match="qty must be an integer"):
        warehouse.receive("болты", bad_qty)


@pytest.mark.parametrize("bad_item", ["", "   ", "\n\t"])
def test_empty_item_name_is_rejected(bad_item):
    warehouse = Warehouse()
    with pytest.raises(ValueError, match="item must not be empty"):
        warehouse.receive(bad_item, 1)


def test_item_name_is_normalized():
    warehouse = Warehouse()
    warehouse.receive("  болты  ", 2)
    assert warehouse.balance("болты") == 2


def test_items_returns_snapshot_not_live_dict():
    warehouse = Warehouse()
    warehouse.receive("болты", 2)
    snapshot = warehouse.items()
    snapshot["болты"] = 999
    assert warehouse.balance("болты") == 2


def test_concurrent_issue_never_goes_negative():
    warehouse = Warehouse()
    warehouse.receive("болты", 50)

    def try_issue(_):
        try:
            warehouse.issue("болты", 1)
        except ValueError:
            return "rejected"

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(try_issue, range(80)))

    assert results.count("rejected") == 30
    assert warehouse.balance("болты") == 0


def test_concurrent_receipts_are_not_lost():
    warehouse = Warehouse()
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda _: warehouse.receive("болты", 10), range(100)))
    assert warehouse.balance("болты") == 1000
