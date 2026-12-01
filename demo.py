"""Небольшой сценарий работы со складом."""

from warehouse import Warehouse


def main() -> None:
    warehouse = Warehouse()
    warehouse.receive("болты", 20)
    warehouse.receive("гайки", 5)
    warehouse.issue("болты", 7)

    print("Остатки:", warehouse.items())

    try:
        warehouse.issue("гайки", 10)
    except ValueError as exc:
        print("Отказ:", exc)

    print("Остаток болтов:", warehouse.balance("болты"))


if __name__ == "__main__":
    main()
