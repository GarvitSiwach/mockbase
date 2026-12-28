import re

from faker import Faker


class DataGenerator:

    def __init__(self, seed=None):
        self.fake = Faker("en_IN")
        self.seed = seed

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_user(self, user_id, fields):
        name = self.fake.name()
        city = self.fake.city()

        username = re.sub(r"[^a-z]", "", name.lower())

        data = {
            "id": user_id,
            "name": name,
            "email": f"{username}.{user_id}@example.com",
            "phone": self.fake.numerify(
                text=self.fake.random_element(
                    elements=(
                        "6#########",
                        "7#########",
                        "8#########",
                        "9#########"
                    )
                )
            ),
            "city": city,
            "address": f"{self.fake.street_address()}, {city}",
            "date_of_birth": self.fake.date_of_birth(
                minimum_age=18,
                maximum_age=60
            ).isoformat(),
            "company": self.fake.company(),
            "job": self.fake.job(),
            "country": "India"
        }

        return {
            key: value
            for key, value in data.items()
            if key in fields
        }

    def generate_users(self, count, fields):
        if count < 0:
            raise ValueError("Count cannot be negative")

        return [
            self.generate_user(i, fields)
            for i in range(1, count + 1)
        ]