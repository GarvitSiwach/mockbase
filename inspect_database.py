import json

from mockbase.database import DatabaseInspector


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        tables = database.get_tables()

        print("\n========== MockBase ==========")

        print(f"\nTotal tables detected: {len(tables)}")

        for table in tables:
            print(f"- {table}")

        schema = database.get_schema()

        print("\nDatabase Schema:\n")

        print(json.dumps(schema, indent=4))

    finally:
        database.close()


if __name__ == "__main__":
    main()