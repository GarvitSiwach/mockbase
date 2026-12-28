import random
import re

from datetime import date, datetime, time, timedelta
from decimal import Decimal

from faker import Faker

from mockbase.dependency import DependencyResolver


class DynamicGenerator:

    def __init__(self, schema, seed=None):
        self.schema = schema
        self.seed = seed
        self.fake = Faker("en_IN")
        self.random = random.Random(seed)

        if seed is not None:
            self.fake.seed_instance(seed)

        self.resolver = DependencyResolver(schema)
        self.data = {}

    def generate_value(self, column, row_id):

        name = column["name"].lower()
        datatype = column["type"].upper()

        if "BOOL" in datatype:
            return self.random.choice([True, False])

        if "DATE" in datatype or "TIME" in datatype:

            day = date(2020, 1, 1) + timedelta(
                days=self.random.randint(0, 2000)
            )

            if "TIME" in datatype:

                clock = time(
                    self.random.randrange(24),
                    self.random.randrange(60)
                )

                if (
                    datatype.startswith("TIME")
                    and not datatype.startswith("TIMESTAMP")
                ):
                    return clock

                return datetime.combine(day, clock)

            return day

        if "INT" in datatype:

            if name == "age":
                return self.random.randint(18, 65)

            if "salary" in name:
                return self.random.randint(20000, 200000)

            if "quantity" in name:
                return self.random.randint(1, 10)

            return self.random.randint(1, 10000)

        if any(
            kind in datatype
            for kind in ("DECIMAL", "NUMERIC")
        ):
            return Decimal(
                self.random.randint(100, 1000000)
            ) / 100

        if any(
            kind in datatype
            for kind in ("FLOAT", "REAL", "DOUBLE")
        ):
            return round(
                self.random.uniform(1, 10000),
                2
            )

        if not any(
            kind in datatype
            for kind in ("CHAR", "TEXT", "STRING")
        ):
            raise ValueError(
                f"Unsupported datatype: {datatype}"
            )

        if "email" in name:
            value = f"user{row_id}@example.com"

        elif "phone" in name or "mobile" in name:
            value = str(
                self.random.randint(
                    6000000000,
                    9999999999
                )
            )

        elif "first_name" in name:
            value = self.fake.first_name()

        elif "last_name" in name:
            value = self.fake.last_name()

        elif "company" in name:
            value = self.fake.company()

        elif "username" in name:
            value = f"user_{row_id}"

        elif "name" in name:
            value = self.fake.name()

        elif "city" in name:
            value = self.fake.city()

        elif "address" in name:
            value = self.fake.address()

        elif "country" in name:
            value = "India"

        elif "job" in name:
            value = self.fake.job()

        elif "description" in name:
            value = self.fake.sentence()

        else:
            value = self.fake.word()

        length = re.search(r"\((\d+)\)", datatype)

        if length:
            maximum_length = int(length.group(1))
            value = value[:maximum_length]

        return value

    def iter_table(self, table_name, count):

        details = self.schema[table_name]

        primary_keys = details["primary_keys"]
        foreign_keys = details["foreign_keys"]

        for row_id in range(1, count + 1):

            record = {}

            for fk in foreign_keys:

                parent_name = fk["references_table"]

                parents = self.data.get(parent_name)

                if not parents:
                    raise ValueError(
                        f"No parent records in {parent_name}"
                    )

                parent = self.random.choice(parents)

                for local, remote in zip(
                    fk["columns"],
                    fk["references_columns"],
                    strict=True
                ):
                    record[local] = parent[remote]

            for column in details["columns"]:

                name = column["name"]

                if name in record:
                    continue

                if name in primary_keys:

                    if "INT" not in column["type"].upper():
                        raise ValueError(
                            f"Unsupported primary key: "
                            f"{table_name}.{name}"
                        )

                    record[name] = row_id

                else:
                    record[name] = self.generate_value(
                        column,
                        row_id
                    )

            yield record

    def generate_table(self, table_name, count):

        return list(
            self.iter_table(table_name, count)
        )

    def validate_counts(self, record_counts):

        unknown = set(record_counts) - set(self.schema)

        if unknown:
            raise ValueError(
                f"Unknown tables: {unknown}"
            )

        for table, count in record_counts.items():

            if type(count) is not int or count < 0:
                raise ValueError(
                    f"Invalid record count for {table}"
                )

    def generate(self, record_counts):

        self.validate_counts(record_counts)

        self.data = {}

        generation_order = (
            self.resolver.get_generation_order()
        )

        for table in generation_order:

            count = record_counts.get(table, 0)

            self.data[table] = self.generate_table(
                table,
                count
            )

        return self.data

    def get_required_keys(self):

        required = {}

        for details in self.schema.values():

            for fk in details["foreign_keys"]:

                parent = fk["references_table"]

                required.setdefault(
                    parent,
                    set()
                ).update(
                    fk["references_columns"]
                )

        return required

    def generate_batches(
        self,
        record_counts,
        batch_size=1000
    ):

        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError(
                "Batch size must be a positive integer"
            )

        self.validate_counts(record_counts)

        self.data = {}

        required = self.get_required_keys()

        generation_order = (
            self.resolver.get_generation_order()
        )

        try:

            for table in generation_order:

                count = record_counts.get(table, 0)

                keys = required.get(table)

                if keys:
                    self.data[table] = []

                batch = []

                for row in self.iter_table(table, count):

                    if keys:

                        cached_keys = {
                            key: row[key]
                            for key in keys
                        }

                        self.data[table].append(
                            cached_keys
                        )

                    batch.append(row)

                    if len(batch) == batch_size:

                        yield table, batch

                        batch = []

                if batch:
                    yield table, batch

        finally:
            self.data = {}