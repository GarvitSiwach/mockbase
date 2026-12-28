import csv
import json
import sqlite3

from decimal import Decimal
from pathlib import Path


EXPORT_FOLDER = max(
    Path("exports").glob("dataset_*"),
    key=lambda path: path.name
)


def test_json_export():
    file_path = EXPORT_FOLDER / "dataset.json"

    with open(file_path, encoding="utf-8") as file:
        data = json.load(file)

    assert len(data["users"]) == 10
    assert len(data["products"]) == 20
    assert len(data["orders"]) == 50


def test_csv_export():
    expected_counts = {
        "users": 10,
        "products": 20,
        "orders": 50
    }

    for table, count in expected_counts.items():

        file_path = EXPORT_FOLDER / "csv" / f"{table}.csv"

        with open(
            file_path,
            newline="",
            encoding="utf-8"
        ) as file:

            records = list(csv.DictReader(file))

        assert len(records) == count


def test_sql_export():
    source = sqlite3.connect(
        "file:mockbase.db?mode=ro",
        uri=True
    )

    target = sqlite3.connect(":memory:")

    try:
        tables = source.execute("""
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        for table in tables:
            target.execute(table[0])

        sql_file = EXPORT_FOLDER / "dataset.sql"

        target.execute("PRAGMA foreign_keys = ON")

        target.executescript(
            sql_file.read_text(encoding="utf-8")
        )

        assert target.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0] == 10

        assert target.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0] == 20

        assert target.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0] == 50

        violations = target.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert violations == []

    finally:
        source.close()
        target.close()


def test_order_amounts():
    file_path = EXPORT_FOLDER / "dataset.json"

    with open(file_path, encoding="utf-8") as file:
        data = json.load(file)

    products = {
        product["id"]: Decimal(product["price"])
        for product in data["products"]
    }

    for order in data["orders"]:

        expected = (
            products[order["product_id"]]
            * order["quantity"]
        )

        assert Decimal(order["total_amount"]) == expected