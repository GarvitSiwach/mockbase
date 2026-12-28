import pytest

from sqlalchemy import text

from mockbase.database import DatabaseInspector
from mockbase.relational import RelationalGenerator
from mockbase.validator import ConstraintValidator


@pytest.fixture
def database(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    db = DatabaseInspector("sqlite:///mockbase.db")

    try:

        with db.engine.begin() as connection:

            connection.execute(text("""
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(150) UNIQUE NOT NULL,
                    phone VARCHAR(15),
                    city VARCHAR(100)
                )
            """))

            connection.execute(text("""
                CREATE TABLE products (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    price DECIMAL(10, 2) NOT NULL,
                    stock INTEGER NOT NULL
                )
            """))

            connection.execute(text("""
                CREATE TABLE orders (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    total_amount DECIMAL(10, 2),

                    FOREIGN KEY (user_id)
                        REFERENCES users(id),

                    FOREIGN KEY (product_id)
                        REFERENCES products(id)
                )
            """))

        db.inspector.clear_cache()

        yield db

    finally:
        db.close()


@pytest.fixture
def schema(database):

    return database.get_schema()


@pytest.fixture
def counts():

    return {
        "users": 10,
        "products": 20,
        "orders": 50
    }


@pytest.fixture
def dataset(schema, counts):

    generator = RelationalGenerator(
        schema,
        seed=42
    )

    return generator.generate(counts)


@pytest.fixture
def validator(database, schema):

    return ConstraintValidator(
        database.engine,
        schema
    )