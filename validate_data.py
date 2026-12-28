from copy import deepcopy

from mockbase.database import DatabaseInspector
from mockbase.relational import RelationalGenerator
from mockbase.validator import ConstraintValidator


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        generator = RelationalGenerator(schema)

        validator = ConstraintValidator(
            database.engine,
            schema
        )

        record_counts = {
            "users": 10,
            "products": 20,
            "orders": 50
        }

        data = generator.generate(record_counts)

        print("\n========== Constraint Validation ==========\n")

        validator.validate(data)

        print("\nValid dataset: PASSED")

        test_cases = [
            ("Duplicate primary key", "users", "id",
             data["users"][0]["id"]),

            ("Duplicate email", "users", "email",
             data["users"][0]["email"]),

            ("Missing required name", "users", "name",
             None),

            ("Invalid foreign key", "orders", "user_id",
             999999)
        ]

        print("\n========== Negative Testing ==========\n")

        for test_name, table, field, value in test_cases:

            invalid_data = deepcopy(data)

            invalid_data[table][1][field] = value

            try:
                validator.validate(invalid_data)

            except ValueError as error:
                print(f"{test_name}: PASSED")
                print(f"Detected: {error}\n")

            else:
                raise AssertionError(
                    f"{test_name}: FAILED"
                )

        print("All validation tests passed.")

    finally:
        database.close()


if __name__ == "__main__":
    main()