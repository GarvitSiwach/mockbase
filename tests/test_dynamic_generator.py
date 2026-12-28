import pytest

from datetime import date
from decimal import Decimal

from mockbase.dynamic_generator import DynamicGenerator


def test_dynamic_generation(schema, counts):

    generator = DynamicGenerator(schema, seed=42)

    data = generator.generate(counts)

    assert len(data["users"]) == 10
    assert len(data["products"]) == 20
    assert len(data["orders"]) == 50


def test_seed_reproducibility(schema, counts):

    first = DynamicGenerator(schema, seed=42)
    second = DynamicGenerator(schema, seed=42)

    assert first.generate(counts) == second.generate(counts)


def test_different_seeds(schema, counts):

    first = DynamicGenerator(schema, seed=42)
    second = DynamicGenerator(schema, seed=100)

    assert first.generate(counts) != second.generate(counts)


def test_batch_generation(schema, counts):

    generator = DynamicGenerator(schema, seed=42)

    total = 0

    for table, batch in generator.generate_batches(
        counts,
        batch_size=7
    ):

        assert len(batch) <= 7

        total += len(batch)

    assert total == 80


def test_invalid_batch_size(schema, counts):

    generator = DynamicGenerator(schema)

    with pytest.raises(ValueError):

        list(
            generator.generate_batches(
                counts,
                batch_size=0
            )
        )


def test_negative_count(schema):

    generator = DynamicGenerator(schema)

    with pytest.raises(ValueError):
        generator.generate({"users": -10})


def test_unknown_table(schema):

    generator = DynamicGenerator(schema)

    with pytest.raises(ValueError):
        generator.generate({"unknown": 10})


def test_missing_parent_records(schema):

    generator = DynamicGenerator(schema)

    with pytest.raises(ValueError):
        generator.generate({"orders": 10})


@pytest.mark.parametrize(
    "name, datatype, expected_type",
    [
        ("name", "VARCHAR(100)", str),
        ("first_name", "VARCHAR(100)", str),
        ("last_name", "VARCHAR(100)", str),
        ("email", "VARCHAR(150)", str),
        ("phone", "VARCHAR(15)", str),
        ("city", "VARCHAR(100)", str),
        ("country", "VARCHAR(100)", str),
        ("address", "TEXT", str),
        ("description", "TEXT", str),
        ("company", "VARCHAR(100)", str),
        ("username", "VARCHAR(100)", str),
        ("job", "VARCHAR(100)", str),
        ("age", "INTEGER", int),
        ("salary", "INTEGER", int),
        ("quantity", "INTEGER", int),
        ("stock", "INTEGER", int),
        ("price", "DECIMAL(10,2)", Decimal),
        ("rating", "FLOAT", float),
        ("active", "BOOLEAN", bool),
        ("created_date", "DATE", date)
    ]
)
def test_column_types(
    schema,
    name,
    datatype,
    expected_type
):

    generator = DynamicGenerator(schema)

    column = {
        "name": name,
        "type": datatype
    }

    value = generator.generate_value(column, 1)

    assert isinstance(value, expected_type)


def test_unsupported_datatype(schema):

    generator = DynamicGenerator(schema)

    with pytest.raises(ValueError):

        generator.generate_value(
            {
                "name": "binary_data",
                "type": "BLOB"
            },
            1
        )