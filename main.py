import json

from mockbase.generator import DataGenerator


def main():
    generator = DataGenerator()

    try:
        count = int(input("Enter number of users: "))

        users = generator.generate_users(count)

        print(json.dumps(users, indent=4, ensure_ascii=False))

        print(f"\nSuccessfully generated {len(users)} users.")

    except ValueError as error:
        print(f"Invalid input: {error}")


if __name__ == "__main__":
    main()