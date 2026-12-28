from sqlalchemy import create_engine, inspect, text


class DatabaseInspector:

    def __init__(self, database_url):
        self.engine = create_engine(database_url)
        self.inspector = inspect(self.engine)

    def get_tables(self):
        return self.inspector.get_table_names()

    def get_columns(self, table_name):
        columns = self.inspector.get_columns(table_name)

        return [
            {
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column["nullable"],
                "default": column["default"]
            }
            for column in columns
        ]

    def get_primary_keys(self, table_name):
        primary_key = self.inspector.get_pk_constraint(table_name)

        return primary_key.get("constrained_columns", [])

    def get_foreign_keys(self, table_name):
        foreign_keys = self.inspector.get_foreign_keys(table_name)

        return [
            {
                "columns": fk["constrained_columns"],
                "references_table": fk["referred_table"],
                "references_columns": fk["referred_columns"]
            }
            for fk in foreign_keys
        ]

    def get_unique_constraints(self, table_name):
        constraints = self.inspector.get_unique_constraints(
            table_name
        )

        unique_columns = [
            constraint["column_names"]
            for constraint in constraints
        ]

        if self.engine.dialect.name == "sqlite":

            with self.engine.connect() as connection:

                indexes = connection.execute(
                    text("""
                        SELECT name
                        FROM pragma_index_list(:table_name)
                        WHERE "unique" = 1
                        AND origin = 'u'
                    """),
                    {"table_name": table_name}
                ).fetchall()

                for index in indexes:
                    columns = connection.execute(
                        text("""
                            SELECT name
                            FROM pragma_index_info(:index_name)
                            ORDER BY seqno
                        """),
                        {"index_name": index[0]}
                    ).fetchall()

                    column_names = [
                        column[0] for column in columns
                    ]

                    if column_names not in unique_columns:
                        unique_columns.append(column_names)

        return unique_columns

    def get_schema(self):
        schema = {}

        for table in self.get_tables():
            schema[table] = {
                "columns": self.get_columns(table),
                "primary_keys": self.get_primary_keys(table),
                "foreign_keys": self.get_foreign_keys(table),
                "unique_constraints": self.get_unique_constraints(
                    table
                )
            }

        return schema

    def close(self):
        self.engine.dispose()