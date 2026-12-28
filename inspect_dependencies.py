from mockbase.database import DatabaseInspector
from mockbase.dependency import DependencyResolver


def main():
    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        resolver = DependencyResolver(schema)

        graph, in_degree = resolver.build_graph()

        print("\n========== MockBase ==========")

        print("\nDependency Graph:")

        for table, dependencies in graph.items():
            print(f"{table} -> {dependencies}")

        print("\nIn-Degree:")

        for table, degree in in_degree.items():
            print(f"{table}: {degree}")

        order = resolver.get_generation_order()

        print("\nGeneration Order:")

        for index, table in enumerate(order, start=1):
            print(f"{index}. {table}")

    except ValueError as error:
        print(f"Error: {error}")

    finally:
        database.close()


if __name__ == "__main__":
    main()