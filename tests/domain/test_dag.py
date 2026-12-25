import unittest
from dataclasses import FrozenInstanceError

from domain.dag import DependencyGraph, ElementNode, NodeKind


def make_node(node_id, dependencies=()):
    return ElementNode(
        node_id,
        node_id,
        NodeKind.PROPOSITION,
        node_id,
        dependencies,
    )


class TestElementNode(unittest.TestCase):
    def test_node_is_immutable(self):
        node = make_node("A")

        with self.assertRaises(FrozenInstanceError):
            node.title = "Changed"


class TestDependencyGraph(unittest.TestCase):
    def test_lookup_dependencies_dependents_and_topological_layers(self):
        root_a = make_node("A")
        root_b = make_node("B")
        branch = make_node("C", ("A",))
        join = make_node("D", ("B", "C"))
        leaf = make_node("E", ("D",))
        graph = DependencyGraph((root_a, root_b, branch, join, leaf))

        self.assertIs(graph.get_node("A"), root_a)
        self.assertEqual(graph.dependencies_of("D"), (root_b, branch))
        self.assertEqual(graph.dependents_of("A"), (branch,))
        self.assertEqual(graph.dependents_of("B"), (join,))
        self.assertEqual(graph.level_of("A"), 0)
        self.assertEqual(graph.level_of("C"), 1)
        self.assertEqual(graph.level_of("D"), 2)
        self.assertEqual(graph.level_of("E"), 3)
        self.assertEqual(
            graph.layers(),
            [(root_a, root_b), (branch,), (join,), (leaf,)],
        )

    def test_empty_graph_has_no_layers(self):
        self.assertEqual(DependencyGraph(()).layers(), [])

    def test_unknown_node_lookups_raise_key_error(self):
        graph = DependencyGraph((make_node("A"),))

        for lookup in (
            graph.get_node,
            graph.dependencies_of,
            graph.dependents_of,
            graph.level_of,
        ):
            with self.subTest(lookup=lookup.__name__):
                with self.assertRaisesRegex(KeyError, "Unknown node ID"):
                    lookup("missing")

    def test_rejects_duplicate_node_ids(self):
        with self.assertRaisesRegex(ValueError, "Duplicate node ID"):
            DependencyGraph((make_node("A"), make_node("A")))

    def test_rejects_duplicate_dependencies(self):
        with self.assertRaisesRegex(ValueError, "Duplicate dependency"):
            DependencyGraph((make_node("A"), make_node("B", ("A", "A"))))

    def test_rejects_unknown_dependencies(self):
        with self.assertRaisesRegex(ValueError, "unknown node"):
            DependencyGraph((make_node("A", ("missing",)),))

    def test_rejects_cycles(self):
        with self.assertRaisesRegex(ValueError, "contains a cycle"):
            DependencyGraph((make_node("A", ("B",)), make_node("B", ("A",))))


if __name__ == "__main__":
    unittest.main()
