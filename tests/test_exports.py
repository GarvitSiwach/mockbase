import csv
import json
import sqlite3

from decimal import Decimal

import pytest

from mockbase.exporter import DataExporter


@pytest.fixture
def exporter(schema, validator):

    return DataExporter(
        schema,
        validator.metadata
    )


def test_json_export(exporter, dataset):

    path = exporter.export_json(dataset)

    assert path.exists()

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    assert len(data["users"]) == 10
    assert len(data["products"]) == 20
    assert len(data["orders"]) == 50


def test_csv_export(exporter, dataset, counts):

    files = exporter.export_csv(dataset)

    assert len(files) == 3

    for path in files:

        assert path.exists()

        with open(
            path,
            newline="",
            encoding="utf-8"
        ) as file:

            records = list(csv.DictReader(file))

        assert len(records) == counts[path.stem]


def test_sql_export(exporter, dataset, database):

    path = exporter.export_sql(dataset)

    assert path.exists()

    connection = sqlite3.connect(":memory:")

    try:

        with database.engine.connect() as source:

            tables = source.exec_driver_sql("""
                SELECT sql
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
            """).fetchall()

        for table in tables:
            connection.execute(table[0])

        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript(
            path.read_text(encoding="utf-8")
        )

        for table, expected in [
            ("users", 10),
            ("products", 20),
            ("orders", 50)
        ]:

            result = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            assert result == expected

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert violations == []

    finally:
        connection.close()


def test_order_amounts(exporter, dataset):

    path = exporter.export_json(dataset)

    with open(path, encoding="utf-8") as file:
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


def test_export_all(exporter, dataset):

    result = exporter.export_all(dataset)

    assert result["json"].exists()
    assert result["sql"].exists()
    assert len(result["csv"]) == 3


def test_empty_csv(exporter):

    files = exporter.export_csv({
        "users": []
    })

    assert len(files) == 1
    assert files[0].exists()


def test_unsupported_serialization():

    with pytest.raises(TypeError):
        DataExporter.serialize_value(object())