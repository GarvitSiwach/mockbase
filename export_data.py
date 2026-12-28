from mockbase.database import DatabaseInspector
from mockbase.relational import RelationalGenerator
from mockbase.validator import ConstraintValidator
from mockbase.exporter import DataExporter


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        generator = RelationalGenerator(
            schema,
            seed=42
        )

        record_counts = {
            "users": 10,
            "products": 20,
            "orders": 50
        }

        print("\n========== MockBase ==========\n")

        data = generator.generate(record_counts)

        print("\n========== Validation ==========\n")

        validator = ConstraintValidator(
            database.engine,
            schema
        )

        validator.validate(data)

        print("\n========== Exporting ==========\n")

        exporter = DataExporter(
            schema,
            validator.metadata
        )

        exporter.export_all(data)

        total_records = sum(
            len(records)
            for records in data.values()
        )

        print("\n========== Export Summary ==========")

        print(f"Total records: {total_records}")
        print(f"Total tables: {len(data)}")
        print("Formats: JSON, CSV, SQL")
        print(f"Location: {exporter.export_folder}")

        print("\nAll exports completed successfully.")

    finally:
        database.close()


if __name__ == "__main__":
    main()