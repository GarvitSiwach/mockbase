import json
from mockbase.generator import DataGenerator


def main():
    generator = DataGenerator()

    available_fields = [
        "id",
        "name",
        "email",
        "phone",
        "city",
        "address",
        "date_of_birth",
        "company",
        "job",
        "country"
    ]

    print("\n========== MockBase ==========")
    print("\nAvailable fields:")
    print(", ".join(available_fields))

    try:
        count = int(input("\nNumber of records: "))

        selected = input(
            "Enter fields separated by commas or 'all': "
        ).strip().lower()

        if selected == "all":
            fields = available_fields
        else:
            fields = [
                field.strip()
                for field in selected.split(",")
            ]

        invalid_fields = set(fields) - set(available_fields)

        if invalid_fields:
            print(f"Invalid fields: {invalid_fields}")
            return

        users = generator.generate_users(count, fields)

        print(json.dumps(users, indent=4, ensure_ascii=False))

        print(f"\nSuccessfully generated {len(users)} records.")

    except ValueError as error:
        print(f"Invalid input: {error}")


if __name__ == "__main__":
    main()