import unittest

from domain.catalog import PROPOSITIONS, build_elements_graph
from domain.dag import NodeKind
from domain.propositions import proposition_i_1, proposition_i_2
from math_framework.geometry import Point


class TestBuildElementsGraph(unittest.TestCase):
    def test_propositions_catalog_exposes_proposition_i_1(self):
        self.assertIs(PROPOSITIONS["PROP.I.1"], proposition_i_1)

    def test_catalog_includes_common_notion_three_and_proposition_i_2(self):
        graph = build_elements_graph()
        common_notion = graph.get_node("CN.3")
        proposition = graph.get_node("PROP.I.2")

        self.assertEqual(common_notion.kind, NodeKind.COMMON_NOTION)
        self.assertEqual(common_notion.title, "C.N. 3")
        self.assertEqual(
            common_notion.statement,
            "If equals be subtracted from equals, the remainders are equal.",
        )
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.2")
        self.assertEqual(
            proposition.statement,
            "Place a straight line equal to a given straight line with one end "
            "at a given point.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.2")),
            (
                "DEF.15",
                "DEF.20",
                "POST.1",
                "POST.2",
                "POST.3",
                "CN.1",
                "CN.3",
                "PROP.I.1",
            ),
        )
        self.assertEqual(graph.level_of("PROP.I.2"), 2)
        self.assertIs(PROPOSITIONS["PROP.I.2"], proposition_i_2)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.2"](
                    Point(0.0, 0.0),
                    Point(2.0, 0.0),
                    Point(2.0, 1.0),
                )
            ),
            10,
        )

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
                "CN.3",
                "PROP.I.1",
                "PROP.I.2",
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
