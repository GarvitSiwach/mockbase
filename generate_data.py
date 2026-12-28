import json

from mockbase.database import DatabaseInspector
from mockbase.relational import RelationalGenerator


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        generator = RelationalGenerator(schema)

        record_counts = {
            "users": 10,
            "products": 20,
            "orders": 50
        }

        print("\n========== MockBase ==========\n")

        data = generator.generate(record_counts)

        print("\n========== Sample Records ==========")

        for table, records in data.items():

            print(f"\n{table.upper()}:")

            print(
                json.dumps(
                    records[:2],
                    indent=4,
                    default=str,
                    ensure_ascii=False
                )
            )

        total_records = sum(
            len(records)
            for records in data.values()
        )

        print("\n========== Generation Summary ==========")

        for table, records in data.items():
            print(f"{table}: {len(records)}")

        print(f"\nTotal records: {total_records}")

        user_ids = {
            user["id"]
            for user in data["users"]
        }

        products = {
            product["id"]: product
            for product in data["products"]
        }

        for order in data["orders"]:

            if order["user_id"] not in user_ids:
                raise ValueError("Invalid user reference")

            if order["product_id"] not in products:
                raise ValueError("Invalid product reference")

            product = products[order["product_id"]]

            expected_amount = (
                product["price"] * order["quantity"]
            )

            if order["total_amount"] != expected_amount:
                raise ValueError("Incorrect order amount")

        print("Referential integrity: PASSED")
        print("Order amount validation: PASSED")

    except ValueError as error:
        print(f"Error: {error}")

    finally:
        database.close()


if __name__ == "__main__":
    main()