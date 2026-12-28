import json

from sqlalchemy import text

from mockbase.database import DatabaseInspector
from mockbase.dynamic_generator import DynamicGenerator
from mockbase.validator import ConstraintValidator


def test_dynamic_generation():

    database = DatabaseInspector("sqlite:///:memory:")

    try:

        with database.engine.begin() as connection:

            connection.execute(text("""
                CREATE TABLE doctors (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(150) UNIQUE NOT NULL,
                    salary INTEGER NOT NULL
                )
            """))

            connection.execute(text("""
                CREATE TABLE patients (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    phone VARCHAR(15),
                    city VARCHAR(100),
                    age INTEGER
                )
            """))

            connection.execute(text("""
                CREATE TABLE appointments (
                    id INTEGER PRIMARY KEY,
                    doctor_id INTEGER NOT NULL,
                    patient_id INTEGER NOT NULL,
                    appointment_date DATE,

                    FOREIGN KEY (doctor_id)
                        REFERENCES doctors(id),

                    FOREIGN KEY (patient_id)
                        REFERENCES patients(id)
                )
            """))

        database.inspector.clear_cache()

        schema = database.get_schema()

        counts = {
            "doctors": 10,
            "patients": 50,
            "appointments": 100
        }

        generator = DynamicGenerator(
            schema,
            seed=42
        )

        print("\n========== MockBase ==========\n")

        data = generator.generate(counts)

        print("\n========== Sample Data ==========")

        for table, count in counts.items():

            assert len(data[table]) == count

            print(f"\n{table.upper()}: {count} rows")

            print(
                json.dumps(
                    data[table][:2],
                    indent=4,
                    default=str,
                    ensure_ascii=False
                )
            )

        print("\n========== Validation ==========\n")

        doctor_ids = {
            row["id"]
            for row in data["doctors"]
        }

        patient_ids = {
            row["id"]
            for row in data["patients"]
        }

        for row in data["appointments"]:

            assert row["doctor_id"] in doctor_ids

            assert row["patient_id"] in patient_ids

        validator = ConstraintValidator(
            database.engine,
            schema
        )

        validator.validate(data)

        print("\nDynamic generation: PASSED")
        print("Foreign key validation: PASSED")
        print("Constraint validation: PASSED")

        print("\n========== Batch Testing ==========\n")

        for size in (1, 7, 10, 1000):

            generator = DynamicGenerator(
                schema,
                seed=42
            )

            actual = {
                table: []
                for table in counts
            }

            for table, batch in generator.generate_batches(
                counts,
                batch_size=size
            ):

                assert 0 < len(batch) <= size

                actual[table].extend(batch)

            assert actual == data, (
                f"Batch mismatch at size {size}"
            )

            print(
                f"Batch size {size}: "
                f"All 160 records match"
            )

        empty = DynamicGenerator(
            schema,
            seed=42
        )

        assert list(empty.generate_batches({})) == []

        print("Empty dataset: PASSED")

        total = sum(
            len(records)
            for records in data.values()
        )

        print("\n========== Final Summary ==========")

        print(f"Total records generated: {total}")
        print("All dynamic generation tests passed.")

    finally:
        database.close()


if __name__ == "__main__":
    test_dynamic_generation()