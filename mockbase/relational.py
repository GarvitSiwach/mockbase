import random
from decimal import Decimal

from faker import Faker

from mockbase.dependency import DependencyResolver
from mockbase.generator import DataGenerator


class RelationalGenerator:

    def __init__(self, schema, seed=None):
        self.schema = schema
        self.seed = seed

        self.fake = Faker("en_IN")
        self.random = random.Random(seed)

        if seed is not None:
            self.fake.seed_instance(seed)

        self.generator = DataGenerator(seed)
        self.resolver = DependencyResolver(schema)
        self.data = {}

    def generate_users(self, count):
        fields = [
            "id",
            "name",
            "email",
            "phone",
            "city"
        ]

        return self.generator.generate_users(count, fields)

    def generate_products(self, count):
        products = []

        product_names = [
            "Laptop",
            "Smartphone",
            "Keyboard",
            "Mouse",
            "Monitor",
            "Headphones",
            "Smartwatch",
            "Tablet",
            "Speaker",
            "Webcam"
        ]

        for i in range(1, count + 1):

            product = {
                "id": i,
                "name": (
                    f"{self.random.choice(product_names)} "
                    f"{self.fake.bothify(text='??-####')}"
                ),
                "price": Decimal(
                    self.random.randint(10000, 10000000)
                ) / 100,
                "stock": self.random.randint(10, 500)
            }

            products.append(product)

        return products

    def generate_orders(self, count):
        orders = []

        users = self.data["users"]
        products = self.data["products"]

        if count > 0 and (not users or not products):
            raise ValueError(
                "Orders require existing users and products."
            )

        for i in range(1, count + 1):

            user = self.random.choice(users)
            product = self.random.choice(products)

            quantity = self.random.randint(1, 5)

            total_amount = product["price"] * quantity

            order = {
                "id": i,
                "user_id": user["id"],
                "product_id": product["id"],
                "quantity": quantity,
                "total_amount": total_amount
            }

            orders.append(order)

        return orders

    def generate(self, record_counts):
        self.data = {}

        generation_order = self.resolver.get_generation_order()

        generators = {
            "users": self.generate_users,
            "products": self.generate_products,
            "orders": self.generate_orders
        }

        for table in generation_order:

            count = record_counts.get(table, 0)

            if type(count) is not int or count < 0:
                raise ValueError(
                    f"Invalid record count for {table}"
                )

            if table not in generators:
                raise ValueError(
                    f"No generator configured for {table}"
                )

            self.data[table] = generators[table](count)

            print(
                f"Generated {count} records for {table}"
            )

        return self.data