from collections import deque


class DependencyResolver:

    def __init__(self, schema):
        self.schema = schema

    def build_graph(self):
        graph = {
            table: []
            for table in self.schema
        }

        in_degree = {
            table: 0
            for table in self.schema
        }

        for table, details in self.schema.items():

            parents = {
                fk["references_table"]
                for fk in details["foreign_keys"]
            }

            for parent in parents:

                if parent not in graph:
                    raise ValueError(
                        f"Referenced table '{parent}' not found"
                    )

                graph[parent].append(table)
                in_degree[table] += 1

        return graph, in_degree

    def get_generation_order(self):
        graph, in_degree = self.build_graph()

        queue = deque(
            table
            for table in in_degree
            if in_degree[table] == 0
        )

        generation_order = []

        while queue:
            current_table = queue.popleft()

            generation_order.append(current_table)

            for dependent_table in graph[current_table]:

                in_degree[dependent_table] -= 1

                if in_degree[dependent_table] == 0:
                    queue.append(dependent_table)

        if len(generation_order) != len(self.schema):
            raise ValueError(
                "Circular dependency detected in database schema"
            )

        return generation_order