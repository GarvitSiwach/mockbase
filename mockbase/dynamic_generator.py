import random
import re

from datetime import date, timedelta
from decimal import Decimal

from faker import Faker

from mockbase.dependency import DependencyResolver


class DynamicGenerator:

    def __init__(self, schema, seed=None):
        self.schema = schema
        self.seed = seed
        self.fake = Faker("en_IN")
        self.random = random.Random(seed)
        self.resolver = DependencyResolver(schema)
        self.data = {}

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_value(self, column, row_id):

        name = column["name"].lower()
        datatype = column["type"].upper()

        if "BOOL" in datatype:
            return self.random.choice([True, False])

        if "DATE" in datatype or "TIME" in datatype:
            generated_date = date(2020, 1, 1) + timedelta(
                days=self.random.randint(0, 2000)
            )

            if "TIME" in datatype:
                from datetime import datetime, time

                return datetime.combine(
                    generated_date,
                    time(
                        self.random.randrange(24),
                        self.random.randrange(60)
                    )
                )

            return generated_date

        if "INT" in datatype:
            if "age" == name:
                return self.random.randint(18, 65)

            if "salary" in name:
                return self.random.randint(20000, 200000)

            if "quantity" in name:
                return self.random.randint(1, 10)

            return self.random.randint(1, 10000)

        if any(
            item in datatype
            for item in ["DECIMAL", "NUMERIC"]
        ):
            return Decimal(
                self.random.randint(100, 1000000)
            ) / 100

        if any(
            item in datatype
            for item in ["FLOAT", "REAL", "DOUBLE"]
        ):
            return round(
                self.random.uniform(1, 10000),
                2
            )

        if not any(
            item in datatype
            for item in ["CHAR", "TEXT", "STRING"]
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

    def generate_table(self, table_name, count):

        details = self.schema[table_name]

        primary_keys = details["primary_keys"]
        foreign_keys = details["foreign_keys"]

        records = []

        for row_id in range(1, count + 1):

            record = {}

            for fk in foreign_keys:

                parent_table = fk["references_table"]

                parent_records = self.data.get(
                    parent_table,
                    []
                )

                if not parent_records:
                    raise ValueError(
                        f"No parent records in {parent_table}"
                    )

                parent = self.random.choice(
                    parent_records
                )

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

                    if "INT" in column["type"].upper():
                        record[name] = row_id
                    else:
                        raise ValueError(
                            f"Unsupported primary key: "
                            f"{table_name}.{name}"
                        )

                else:
                    record[name] = self.generate_value(
                        column,
                        row_id
                    )

            records.append(record)

        return records

    def generate(self, record_counts):

        self.data = {}

        unknown_tables = (
            set(record_counts) - set(self.schema)
        )

        if unknown_tables:
            raise ValueError(
                f"Unknown tables: {unknown_tables}"
            )

        generation_order = (
            self.resolver.get_generation_order()
        )

        for table_name in generation_order:

            count = record_counts.get(table_name, 0)

            if type(count) is not int or count < 0:
                raise ValueError(
                    f"Invalid count for {table_name}"
                )

            self.data[table_name] = self.generate_table(
                table_name,
                count
            )

            print(
                f"Generated {count} records "
                f"for {table_name}"
            )

        return self.data