import argparse
import json
import time

from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

from mockbase.database import DatabaseInspector
from mockbase.dependency import DependencyResolver
from mockbase.relational import RelationalGenerator
from mockbase.validator import ConstraintValidator
from mockbase.exporter import DataExporter


def inspect_database(database):

    schema = database.get_schema()

    print("\n========== MockBase ==========")

    print(f"\nTotal tables: {len(schema)}")

    print(
        json.dumps(
            schema,
            indent=4,
            default=str
        )
    )


def show_dependencies(database):

    schema = database.get_schema()

    resolver = DependencyResolver(schema)

    graph, in_degree = resolver.build_graph()

    print("\n========== Dependency Graph ==========\n")

    for table, dependencies in graph.items():

        print(f"{table} -> {dependencies}")

    print("\n========== Generation Order ==========\n")

    order = resolver.get_generation_order()

    for index, table in enumerate(order, start=1):

        print(f"{index}. {table}")


def generate_data(database, args):

    schema = database.get_schema()

    if set(schema) != {
        "users",
        "products",
        "orders"
    }:
        raise ValueError(
            "This command currently requires the "
            "sample e-commerce schema."
        )

    counts = {
        "users": args.users,
        "products": args.products,
        "orders": args.orders
    }

    start_time = time.perf_counter()

    generator = RelationalGenerator(
        schema,
        seed=args.seed
    )

    print("\n========== Data Generation ==========\n")

    data = generator.generate(counts)

    print("\n========== Validation ==========\n")

    validator = ConstraintValidator(
        database.engine,
        schema
    )

    validator.validate(data)

    print("\n========== Export ==========\n")

    exporter = DataExporter(
        schema,
        validator.metadata
    )

    if args.format == "json":
        exporter.export_json(data)

    elif args.format == "csv":
        exporter.export_csv(data)

    elif args.format == "sql":
        exporter.export_sql(data)

    else:
        exporter.export_all(data)

    elapsed = time.perf_counter() - start_time

    total = sum(
        len(records)
        for records in data.values()
    )

    print("\n========== Summary ==========\n")

    print(f"Total records: {total:,}")
    print(f"Seed: {args.seed}")
    print(f"Export format: {args.format.upper()}")
    print(f"Execution time: {elapsed:.3f} seconds")
    print(f"Export location: {exporter.export_folder}")

    print("\nGeneration completed successfully.")


def main():

    parser = argparse.ArgumentParser(
        prog="mockbase",
        description="MockBase - Relational Test Data Generator"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="MockBase 0.1.0"
    )

    parser.add_argument(
        "--database",
        default="mockbase.db",
        help="Path to SQLite database"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    subparsers.add_parser(
        "inspect",
        help="Inspect database schema"
    )

    subparsers.add_parser(
        "dependencies",
        help="Display table dependencies"
    )

    generate_parser = subparsers.add_parser(
        "generate",
        help="Generate synthetic e-commerce data"
    )

    generate_parser.add_argument(
        "--users",
        type=int,
        default=10
    )

    generate_parser.add_argument(
        "--products",
        type=int,
        default=20
    )

    generate_parser.add_argument(
        "--orders",
        type=int,
        default=50
    )

    generate_parser.add_argument(
        "--seed",
        type=int,
        default=42
    )

    generate_parser.add_argument(
        "--format",
        choices=["json", "csv", "sql", "all"],
        default="all"
    )

    args = parser.parse_args()

    database_path = Path(args.database)

    if not database_path.is_file():

        parser.error(
            f"Database not found: {database_path}"
        )

    database = None

    try:

        database = DatabaseInspector(
            f"sqlite:///{database_path.resolve()}"
        )

        if args.command == "inspect":
            inspect_database(database)

        elif args.command == "dependencies":
            show_dependencies(database)

        elif args.command == "generate":
            generate_data(database, args)

    except (
        ValueError,
        OSError,
        SQLAlchemyError
    ) as error:

        parser.error(str(error))

    finally:

        if database is not None:
            database.close()


if __name__ == "__main__":
    main()