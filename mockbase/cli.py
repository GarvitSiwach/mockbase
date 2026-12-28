import csv
import json

from contextlib import contextmanager, ExitStack
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import typer

from rich.console import Console
from rich.progress import Progress
from rich.table import Table

from sqlalchemy import URL, create_engine, select
from sqlalchemy.exc import SQLAlchemyError

from .database import DatabaseInspector
from .dependency import DependencyResolver
from .dynamic_generator import DynamicGenerator
from .relational import RelationalGenerator
from .validator import ConstraintValidator


app = typer.Typer(
    no_args_is_help=True,
    help="Generate relational SQLite test data."
)

out = Console()

sample = {
    "users": 10,
    "products": 20,
    "orders": 50
}


@app.callback(invoke_without_command=True)
def root(
    ctx: typer.Context,
    version: bool = False,
    database: Path = Path("mockbase.db")
):

    if version:
        typer.echo("MockBase 0.2.0")
        raise typer.Exit()

    ctx.obj = database

    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@contextmanager
def source(path):

    db = None

    try:

        if not path.is_file():
            raise ValueError(
                f"Database file missing: {path}"
            )

        db = DatabaseInspector(
            URL.create(
                "sqlite",
                database=str(path.resolve())
            )
        )

        schema = db.get_schema()

        if not schema:
            raise ValueError("No tables found.")

        yield db, schema

    except (
        ValueError,
        OSError,
        SQLAlchemyError
    ) as exc:

        out.print(
            f"Error: {exc}",
            style="red",
            markup=False
        )

        raise typer.Exit(1) from exc

    finally:

        if db is not None:
            db.close()


@app.command()
def inspect(
    ctx: typer.Context,
    database: Path | None = None
):
    """Show columns, keys and unique constraints."""

    with source(database or ctx.obj) as (_, schema):

        out.print_json(data=schema)


@app.command()
def dependencies(
    ctx: typer.Context,
    database: Path | None = None
):
    """Show generation order and parent tables."""

    with source(database or ctx.obj) as (_, schema):

        report = Table(
            "Order",
            "Table",
            "Depends on"
        )

        resolver = DependencyResolver(schema)

        order = resolver.get_generation_order()

        for i, name in enumerate(order, 1):

            parents = [
                fk["references_table"]
                for fk in schema[name]["foreign_keys"]
            ]

            report.add_row(
                str(i),
                name,
                ", ".join(parents) or "-"
            )

        out.print(report)


def write_exports(
    conn,
    metadata,
    order,
    folder,
    fmt,
    size
):

    with ExitStack() as stack:

        def open_file(name):

            return stack.enter_context(
                (folder / name).open(
                    "w",
                    encoding="utf-8",
                    newline=""
                )
            )

        js = (
            open_file("dataset.json")
            if fmt in ("all", "json")
            else None
        )

        sql = (
            open_file("dataset.sql")
            if fmt in ("all", "sql")
            else None
        )

        if js:
            js.write("{")

        if sql:
            sql.write(
                "PRAGMA foreign_keys=ON;\n"
                "BEGIN;\n"
            )

        for index, name in enumerate(order):

            table = metadata.tables[name]

            if js:

                js.write(
                    ("," if index else "")
                    + json.dumps(name)
                    + ":["
                )

            with ExitStack() as files:

                writer = None

                if fmt in ("all", "csv"):

                    if not name.isidentifier():
                        raise ValueError(
                            f"Unsupported CSV filename: {name}"
                        )

                    (folder / "csv").mkdir(
                        exist_ok=True
                    )

                    file = files.enter_context(
                        (
                            folder / "csv" / f"{name}.csv"
                        ).open(
                            "x",
                            newline="",
                            encoding="utf-8"
                        )
                    )

                    writer = csv.DictWriter(
                        file,
                        fieldnames=list(
                            table.columns.keys()
                        )
                    )

                    writer.writeheader()

                first = True

                result = conn.execute(
                    select(table)
                ).mappings()

                for batch in result.partitions(size):

                    for row in batch:

                        values = dict(row)

                        if writer:
                            writer.writerow(values)

                        if js:

                            js.write(
                                ("" if first else ",")
                                + json.dumps(
                                    values,
                                    default=str
                                )
                            )

                            first = False

                        if sql:

                            stmt = table.insert().values(
                                **values
                            )

                            compiled = stmt.compile(
                                dialect=conn.dialect,
                                compile_kwargs={
                                    "literal_binds": True
                                }
                            )

                            sql.write(
                                str(compiled) + ";\n"
                            )

            if js:
                js.write("]")

        if js:
            js.write("}\n")

        if sql:
            sql.write("COMMIT;\n")


@app.command()
@app.command("validate")
def generate(
    ctx: typer.Context,
    database: Path | None = None,
    table: list[str] = typer.Option(
        [],
        "--table",
        help="Repeat NAME=COUNT"
    ),
    rows: int | None = typer.Option(
        None,
        min=0,
        help="Rows per table"
    ),
    users: int | None = None,
    products: int | None = None,
    orders: int | None = None,
    seed: int = 42,
    batch_size: int = typer.Option(
        1000,
        min=1
    ),
    format: str = "all",
    interactive: bool = False,
    validate_only: bool = False
):
    """Generate and validate synthetic relational data."""

    start = perf_counter()

    with source(database or ctx.obj) as (db, schema):

        if format not in (
            "all",
            "csv",
            "json",
            "sql"
        ):

            raise ValueError(
                "Format must be all, csv, json or sql."
            )

        resolver = DependencyResolver(schema)

        order = resolver.get_generation_order()

        legacy = {
            "users": users,
            "products": products,
            "orders": orders
        }

        generic = (
            bool(table)
            or rows is not None
            or interactive
            or set(schema) != set(sample)
        )

        if generic:

            if any(
                value is not None
                for value in legacy.values()
            ):

                raise ValueError(
                    "Use --table for custom counts "
                    "in dynamic mode."
                )

            counts = dict.fromkeys(
                order,
                rows if rows is not None else 0
            )

            if not (
                table
                or interactive
                or rows is not None
            ):

                raise ValueError(
                    "Supply --rows, --table or --interactive."
                )

            for item in table:

                key, separator, value = item.partition("=")

                if not separator or key not in schema:

                    raise ValueError(
                        f"Invalid table specification: {item}"
                    )

                counts[key] = int(value)

            if interactive:

                for key in order:

                    counts[key] = typer.prompt(
                        key,
                        default=counts[key],
                        type=int
                    )

            generator = DynamicGenerator(
                schema,
                seed
            )

            batches = generator.generate_batches(
                counts,
                batch_size
            )

        else:

            counts = {
                key: sample[key] if value is None else value
                for key, value in legacy.items()
            }

            generator = RelationalGenerator(
                schema,
                seed
            )

            data = generator.generate(counts)

            batches = (
                (
                    key,
                    data[key][i:i + batch_size]
                )
                for key in order
                for i in range(
                    0,
                    len(data[key]),
                    batch_size
                )
            )

        if any(
            value < 0
            for value in counts.values()
        ):

            raise ValueError(
                "Counts must be nonnegative."
            )

        metadata = ConstraintValidator(
            db.engine,
            schema
        ).metadata

        with TemporaryDirectory() as tmp:

            engine = create_engine(
                URL.create(
                    "sqlite",
                    database=str(
                        Path(tmp) / "check.db"
                    )
                )
            )

            try:

                with engine.begin() as conn, Progress() as progress:

                    conn.exec_driver_sql(
                        "PRAGMA foreign_keys=ON"
                    )

                    metadata.create_all(conn)

                    job = progress.add_task(
                        "Validating",
                        total=sum(counts.values())
                    )

                    for name, batch in batches:

                        conn.execute(
                            metadata.tables[name].insert(),
                            batch
                        )

                        progress.advance(
                            job,
                            len(batch)
                        )

                if (
                    ctx.command.name != "validate"
                    and not validate_only
                ):

                    Path("exports").mkdir(
                        exist_ok=True
                    )

                    timestamp = datetime.now().strftime(
                        "dataset_%Y%m%d_%H%M%S_%f"
                    )

                    dest = Path("exports") / timestamp

                    with (
                        TemporaryDirectory(dir="exports") as work,
                        engine.connect() as conn
                    ):

                        folder = Path(work) / "output"

                        folder.mkdir()

                        write_exports(
                            conn,
                            metadata,
                            order,
                            folder,
                            format,
                            batch_size
                        )

                        folder.rename(dest)

                    out.print(
                        f"Saved to {dest}",
                        style="green"
                    )

            finally:
                engine.dispose()

        elapsed = perf_counter() - start

        out.print(
            f"Validated {sum(counts.values()):,} "
            f"rows in {elapsed:.3f}s",
            style="bold green"
        )


if __name__ == "__main__":
    app()