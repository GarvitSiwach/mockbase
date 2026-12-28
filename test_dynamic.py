import json

from sqlalchemy import text

from mockbase.database import DatabaseInspector
from mockbase.dynamic_generator import DynamicGenerator
from mockbase.validator import ConstraintValidator


def main():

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

        generator = DynamicGenerator(
            schema,
            seed=42
        )

        counts = {
            "doctors": 10,
            "patients": 50,
            "appointments": 100
        }

        print("\n========== MockBase ==========\n")

        data = generator.generate(counts)

        print("\n========== Sample Data ==========")

        for table, records in data.items():

            print(f"\n{table.upper()}")

            print(
                json.dumps(
                    records[:2],
                    indent=4,
                    default=str,
                    ensure_ascii=False
                )
            )

        print("\n========== Validation ==========\n")

        validator = ConstraintValidator(
            database.engine,
            schema
        )

        validator.validate(data)

        assert len(data["doctors"]) == 10
        assert len(data["patients"]) == 50
        assert len(data["appointments"]) == 100

        doctor_ids = {
            doctor["id"]
            for doctor in data["doctors"]
        }

        patient_ids = {
            patient["id"]
            for patient in data["patients"]
        }

        for appointment in data["appointments"]:

            assert appointment["doctor_id"] in doctor_ids

            assert appointment["patient_id"] in patient_ids

        print("\nDynamic generation: PASSED")
        print("Foreign key validation: PASSED")
        print("Constraint validation: PASSED")

        total = sum(
            len(records)
            for records in data.values()
        )

        print(f"Total records generated: {total}")

    finally:
        database.close()


if __name__ == "__main__":
    main()