import csv
import json

from pathlib import Path

from typer.testing import CliRunner

from mockbase.cli import app


runner = CliRunner()


def test_version():

    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert "MockBase" in result.output


def test_help():

    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "generate" in result.output


def test_inspect(database):

    result = runner.invoke(app, ["inspect"])

    assert result.exit_code == 0
    assert "users" in result.output
    assert "products" in result.output
    assert "orders" in result.output


def test_dependencies(database):

    result = runner.invoke(app, ["dependencies"])

    assert result.exit_code == 0
    assert "orders" in result.output


def test_generate(database):

    result = runner.invoke(app, [
        "generate",
        "--users", "10",
        "--products", "20",
        "--orders", "50"
    ])

    assert result.exit_code == 0, result.output

    folder = next(Path("exports").glob("dataset_*"))

    assert (folder / "dataset.json").exists()
    assert (folder / "dataset.sql").exists()
    assert (folder / "csv" / "users.csv").exists()


def test_generate_json(database):

    result = runner.invoke(app, [
        "generate",
        "--rows", "10",
        "--format", "json"
    ])

    assert result.exit_code == 0, result.output

    path = next(Path("exports").glob("*/dataset.json"))

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert len(data["users"]) == 10
    assert len(data["products"]) == 10
    assert len(data["orders"]) == 10


def test_generate_csv(database):

    result = runner.invoke(app, [
        "generate",
        "--rows", "20",
        "--format", "csv",
        "--batch-size", "7"
    ])

    assert result.exit_code == 0, result.output

    files = list(Path("exports").glob("*/csv/*.csv"))

    assert len(files) == 3

    for path in files:

        with open(path, encoding="utf-8") as file:
            assert len(list(csv.DictReader(file))) == 20


def test_generate_sql(database):

    result = runner.invoke(app, [
        "generate",
        "--rows", "10",
        "--format", "sql"
    ])

    assert result.exit_code == 0, result.output

    path = next(Path("exports").glob("*/dataset.sql"))

    assert "INSERT INTO" in path.read_text(
        encoding="utf-8"
    )


def test_validate(database):

    result = runner.invoke(app, [
        "validate",
        "--rows", "10"
    ])

    assert result.exit_code == 0, result.output
    assert not Path("exports").exists()


def test_invalid_database(database):

    result = runner.invoke(app, [
        "inspect",
        "--database", "missing.db"
    ])

    assert result.exit_code != 0


def test_invalid_format(database):

    result = runner.invoke(app, [
        "generate",
        "--format", "invalid"
    ])

    assert result.exit_code != 0


def test_negative_rows(database):

    result = runner.invoke(app, [
        "generate",
        "--rows", "-10"
    ])

    assert result.exit_code != 0


def test_custom_tables(database):

    result = runner.invoke(app, [
        "generate",
        "--table", "users=10",
        "--table", "products=20",
        "--table", "orders=30"
    ])

    assert result.exit_code == 0, result.output


def test_invalid_table(database):

    result = runner.invoke(app, [
        "generate",
        "--table", "unknown=10"
    ])

    assert result.exit_code != 0


def test_interactive(database):

    result = runner.invoke(
        app,
        ["generate", "--interactive"],
        input="10\n10\n10\n"
    )

    assert result.exit_code == 0, result.output