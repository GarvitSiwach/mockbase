from sqlalchemy import (
    create_engine,
    MetaData,
    UniqueConstraint,
    event
)

from sqlalchemy.exc import IntegrityError

from mockbase.dependency import DependencyResolver


class ConstraintValidator:

    def __init__(self, source_engine, schema):
        self.schema = schema
        self.resolver = DependencyResolver(schema)

        self.metadata = MetaData()
        self.metadata.reflect(bind=source_engine)

        self.restore_unique_constraints()

    def restore_unique_constraints(self):

        for table_name, details in self.schema.items():

            table = self.metadata.tables[table_name]

            existing_constraints = {
                tuple(column.name for column in constraint.columns)
                for constraint in table.constraints
                if isinstance(constraint, UniqueConstraint)
            }

            for columns in details["unique_constraints"]:

                column_tuple = tuple(columns)

                if column_tuple not in existing_constraints:

                    table.append_constraint(
                        UniqueConstraint(*columns)
                    )

                    existing_constraints.add(column_tuple)

    def validate(self, data):

        engine = create_engine("sqlite:///:memory:")

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, record):
            connection.execute("PRAGMA foreign_keys = ON")

        try:
            self.metadata.create_all(engine)

            generation_order = (
                self.resolver.get_generation_order()
            )

            unknown_tables = set(data) - set(self.schema)

            if unknown_tables:
                raise ValueError(
                    f"Unknown tables: {unknown_tables}"
                )

            with engine.begin() as connection:

                for table_name in generation_order:

                    records = data.get(table_name, [])

                    if not records:
                        continue

                    table = self.metadata.tables[table_name]

                    for index, record in enumerate(
                        records, start=1
                    ):

                        try:
                            connection.execute(
                                table.insert().values(**record)
                            )

                        except IntegrityError as error:
                            raise ValueError(
                                f"Table: {table_name}, "
                                f"Record: {index}, "
                                f"Error: {error.orig}"
                            ) from error

                    print(
                        f"{table_name}: "
                        f"{len(records)} records validated"
                    )

            return True

        finally:
            engine.dispose()