from mockbase.database import DatabaseInspector
from mockbase.relational import RelationalGenerator


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        counts = {
            "users": 10,
            "products": 20,
            "orders": 50
        }

        generator1 = RelationalGenerator(schema, seed=42)
        generator2 = RelationalGenerator(schema, seed=42)
        generator3 = RelationalGenerator(schema, seed=100)

        data1 = generator1.generate(counts)
        data2 = generator2.generate(counts)
        data3 = generator3.generate(counts)

        print("\n========== Seed Testing ==========\n")

        assert data1 == data2, "Same seed test failed"

        print("Same seed reproducibility: PASSED")

        assert data1 != data3, "Different seed test failed"

        print("Different seed variation: PASSED")

        for table in counts:
            assert data1[table] == data2[table]

            print(f"{table}: Reproducibility PASSED")

        print("\nAll seed tests passed.")

    finally:
        database.close()


if __name__ == "__main__":
    main()