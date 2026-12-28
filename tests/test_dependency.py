import pytest

from mockbase.dependency import DependencyResolver


def test_generation_order(schema):

    resolver = DependencyResolver(schema)

    order = resolver.get_generation_order()

    assert order.index("users") < order.index("orders")
    assert order.index("products") < order.index("orders")


def test_graph(schema):

    resolver = DependencyResolver(schema)

    graph, in_degree = resolver.build_graph()

    assert "orders" in graph["users"]
    assert "orders" in graph["products"]

    assert in_degree["orders"] == 2
    assert in_degree["users"] == 0
    assert in_degree["products"] == 0


def test_circular_dependency():

    schema = {
        "a": {
            "foreign_keys": [
                {"references_table": "b"}
            ]
        },
        "b": {
            "foreign_keys": [
                {"references_table": "a"}
            ]
        }
    }

    resolver = DependencyResolver(schema)

    with pytest.raises(ValueError):
        resolver.get_generation_order()


def test_missing_parent():

    schema = {
        "orders": {
            "foreign_keys": [
                {"references_table": "missing"}
            ]
        }
    }

    resolver = DependencyResolver(schema)

    with pytest.raises(ValueError):
        resolver.build_graph()


def test_empty_schema():

    resolver = DependencyResolver({})

    assert resolver.get_generation_order() == []