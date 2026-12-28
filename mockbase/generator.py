from faker import Faker


class DataGenerator:

    def __init__(self):
        self.fake = Faker("en_IN")

    def generate_user(self, user_id):
        return {
            "id": user_id,
            "name": self.fake.name(),
            "email": f"{self.fake.user_name()}{user_id}@example.com",
            "phone": self.fake.phone_number(),
            "city": self.fake.city(),
            "address": self.fake.address(),
            "date_of_birth": self.fake.date_of_birth(
                minimum_age=18,
                maximum_age=60
            ).isoformat()
        }

    def generate_users(self, count):
        if count < 0:
            raise ValueError("Count cannot be negative")

        users = []

        for i in range(1, count + 1):
            user = self.generate_user(i)
            users.append(user)

        return users