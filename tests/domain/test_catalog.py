import unittest

from domain.catalog import PROPOSITIONS, build_elements_graph
from domain.dag import NodeKind
from domain.propositions import proposition_i_1


class TestBuildElementsGraph(unittest.TestCase):
    def test_propositions_catalog_exposes_proposition_i_1(self):
        self.assertIs(PROPOSITIONS["PROP.I.1"], proposition_i_1)

    def test_catalog_contains_expected_items_and_proposition_dependencies(self):
        graph = build_elements_graph()

        self.assertEqual(
            {node.id for layer in graph.layers() for node in layer},
            {
                "DEF.15",
                "DEF.20",
                "POST.1",
                "POST.2",
                "POST.3",
                "POST.4",
                "POST.5",
                "CN.1",
                "PROP.I.1",
            },
        )
        self.assertEqual(graph.get_node("DEF.15").kind, NodeKind.DEFINITION)
        self.assertEqual(graph.get_node("POST.1").kind, NodeKind.POSTULATE)
        self.assertEqual(
            graph.get_node("CN.1").kind,
            NodeKind.COMMON_NOTION,
        )
        proposition = graph.get_node("PROP.I.1")
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.1")),
            ("DEF.15", "DEF.20", "POST.1", "POST.3", "CN.1"),
        )
        self.assertEqual(graph.level_of("PROP.I.1"), 1)


if __name__ == "__main__":
    unittest.main()
