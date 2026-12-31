import unittest

from domain.catalog import PROPOSITIONS, build_elements_graph
from domain.dag import NodeKind
from domain.propositions import (
    proposition_i_1,
    proposition_i_2,
    proposition_i_3,
    proposition_i_4,
    proposition_i_5,
    proposition_i_6,
    proposition_i_7,
    proposition_i_8,
    proposition_i_9,
    proposition_i_10,
    proposition_i_11,
    proposition_i_12,
    proposition_i_13,
    proposition_i_14,
)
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

    def test_catalog_includes_proposition_i_3(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.3")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.3")
        self.assertEqual(
            proposition.statement,
            "Given two unequal straight lines, cut off from the greater a "
            "straight line equal to the less.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.3")),
            ("DEF.15", "POST.3", "CN.1", "PROP.I.2"),
        )
        self.assertEqual(graph.level_of("PROP.I.3"), 3)
        self.assertIs(PROPOSITIONS["PROP.I.3"], proposition_i_3)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.3"](
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    Point(0.0, 2.0),
                    Point(1.5, 2.0),
                )
            ),
            5,
        )

    def test_catalog_includes_common_notion_four_and_proposition_i_4(self):
        graph = build_elements_graph()
        common_notion = graph.get_node("CN.4")
        proposition = graph.get_node("PROP.I.4")

        self.assertEqual(common_notion.kind, NodeKind.COMMON_NOTION)
        self.assertEqual(common_notion.title, "C.N. 4")
        self.assertEqual(
            common_notion.statement,
            "Things which coincide with one another are equal to one another.",
        )
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.4")
        self.assertEqual(
            proposition.statement,
            "If two triangles have two sides equal to two sides respectively, "
            "and have the angles contained by the equal straight lines equal, "
            "they also have the base equal to the base, the triangle equal to "
            "the triangle, and the remaining angles equal to the remaining "
            "angles respectively.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.4")),
            ("CN.4",),
        )
        self.assertEqual(graph.level_of("PROP.I.4"), 1)
        layer_one_ids = {
            node.id for node in graph.layers()[1]
        }
        self.assertTrue({"PROP.I.1", "PROP.I.4"} <= layer_one_ids)
        self.assertIs(PROPOSITIONS["PROP.I.4"], proposition_i_4)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.4"](
                    Point(0.0, 0.0),
                    Point(3.0, 0.0),
                    Point(1.0, 2.0),
                    Point(6.0, 0.0),
                    Point(6.0, 3.0),
                    Point(4.0, 1.0),
                )
            ),
            7,
        )

    def test_catalog_includes_proposition_i_5(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.5")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.5")
        self.assertEqual(
            proposition.statement,
            "In isosceles triangles the angles at the base are equal to one "
            "another, and, if the equal straight lines be produced further, "
            "the angles under the base will be equal to one another.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.5")),
            ("POST.1", "POST.2", "CN.3", "PROP.I.3", "PROP.I.4"),
        )
        self.assertEqual(graph.level_of("PROP.I.5"), 4)
        self.assertIs(PROPOSITIONS["PROP.I.5"], proposition_i_5)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.5"](
                    Point(0.0, 3.0),
                    Point(-2.0, 0.0),
                    Point(2.0, 0.0),
                )
            ),
            8,
        )

    def test_catalog_includes_common_notion_five_and_proposition_i_6(self):
        graph = build_elements_graph()
        common_notion = graph.get_node("CN.5")
        proposition = graph.get_node("PROP.I.6")

        self.assertEqual(common_notion.kind, NodeKind.COMMON_NOTION)
        self.assertEqual(common_notion.title, "C.N. 5")
        self.assertEqual(
            common_notion.statement,
            "The whole is greater than the part.",
        )
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.6")
        self.assertEqual(
            proposition.statement,
            "If in a triangle two angles be equal to one another, the sides "
            "which subtend the equal angles are equal to one another.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.6")),
            ("POST.1", "CN.5", "PROP.I.3", "PROP.I.4"),
        )
        self.assertEqual(graph.level_of("PROP.I.6"), 4)
        layer_four_ids = {node.id for node in graph.layers()[4]}
        self.assertTrue({"PROP.I.5", "PROP.I.6"} <= layer_four_ids)
        self.assertIs(PROPOSITIONS["PROP.I.6"], proposition_i_6)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.6"](
                    Point(0.0, 3.0),
                    Point(-2.0, 0.0),
                    Point(2.0, 0.0),
                )
            ),
            8,
        )

    def test_catalog_includes_proposition_i_7(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.7")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.7")
        self.assertEqual(
            proposition.statement,
            "Given two straight lines constructed on one side of a straight "
            "line from its extremities, there cannot be another pair of "
            "straight lines on the same side meeting at another point.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.7")),
            ("POST.1", "CN.5", "PROP.I.5"),
        )
        self.assertEqual(graph.level_of("PROP.I.7"), 5)
        layer_five_ids = {node.id for node in graph.layers()[5]}
        self.assertIn("PROP.I.7", layer_five_ids)
        self.assertIs(PROPOSITIONS["PROP.I.7"], proposition_i_7)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.7"](
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    Point(1.5, 2.5),
                )
            ),
            9,
        )

    def test_catalog_includes_proposition_i_8(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.8")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.8")
        self.assertEqual(
            proposition.statement,
            "If two triangles have the two sides equal to two sides "
            "respectively and also have the base equal to the base, they "
            "have the same angles contained by the equal straight lines.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.8")),
            ("CN.4", "PROP.I.7"),
        )
        self.assertEqual(graph.level_of("PROP.I.8"), 6)
        layer_six_ids = {node.id for node in graph.layers()[6]}
        self.assertIn("PROP.I.8", layer_six_ids)
        self.assertIs(PROPOSITIONS["PROP.I.8"], proposition_i_8)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.8"](
                    Point(0.0, 0.0),
                    Point(3.0, 0.0),
                    Point(1.0, 2.0),
                    Point(6.0, 0.0),
                    Point(9.0, 0.0),
                    Point(7.0, 2.0),
                )
            ),
            8,
        )

    def test_catalog_includes_proposition_i_9(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.9")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.9")
        self.assertEqual(
            proposition.statement,
            "Bisect a given rectilineal angle.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.9")),
            ("DEF.20", "POST.1", "PROP.I.1", "PROP.I.3", "PROP.I.8"),
        )
        self.assertEqual(graph.level_of("PROP.I.9"), 7)
        layer_seven_ids = {node.id for node in graph.layers()[7]}
        self.assertIn("PROP.I.9", layer_seven_ids)
        self.assertIs(PROPOSITIONS["PROP.I.9"], proposition_i_9)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.9"](
                    Point(0.0, 0.0),
                    Point(3.0, 0.0),
                    Point(1.0, 2.0),
                )
            ),
            9,
        )

    def test_catalog_includes_proposition_i_10(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.10")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.10")
        self.assertEqual(
            proposition.statement,
            "Bisect a given finite straight line.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.10")),
            ("DEF.20", "POST.1", "PROP.I.1", "PROP.I.4", "PROP.I.9"),
        )
        self.assertEqual(graph.level_of("PROP.I.10"), 8)
        layer_eight_ids = {node.id for node in graph.layers()[8]}
        self.assertIn("PROP.I.10", layer_eight_ids)
        self.assertIs(PROPOSITIONS["PROP.I.10"], proposition_i_10)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.10"](
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                )
            ),
            6,
        )

    def test_catalog_includes_definition_ten_and_proposition_i_11(self):
        graph = build_elements_graph()
        definition = graph.get_node("DEF.10")
        proposition = graph.get_node("PROP.I.11")

        self.assertEqual(definition.kind, NodeKind.DEFINITION)
        self.assertEqual(definition.title, "Def. 10")
        self.assertEqual(
            definition.statement,
            "When a straight line set up on a straight line makes the adjacent "
            "angles equal to one another, each of the equal angles is right.",
        )
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.11")
        self.assertEqual(
            proposition.statement,
            "Draw a straight line at right angles to a given straight line "
            "from a given point on it.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.11")),
            ("DEF.10", "DEF.20", "POST.1", "PROP.I.1", "PROP.I.3", "PROP.I.8"),
        )
        self.assertEqual(graph.level_of("PROP.I.11"), 7)
        layer_seven_ids = {node.id for node in graph.layers()[7]}
        self.assertIn("PROP.I.11", layer_seven_ids)
        self.assertIs(PROPOSITIONS["PROP.I.11"], proposition_i_11)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.11"](
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    Point(2.0, 0.0),
                )
            ),
            9,
        )

    def test_catalog_includes_proposition_i_12(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.12")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.12")
        self.assertEqual(
            proposition.statement,
            "To a given infinite straight line, from a given point which is "
            "not on it, to draw a perpendicular straight line.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.12")),
            ("DEF.10", "DEF.15", "POST.1", "POST.3", "PROP.I.8", "PROP.I.10"),
        )
        self.assertEqual(graph.level_of("PROP.I.12"), 9)
        layer_nine_ids = {node.id for node in graph.layers()[9]}
        self.assertIn("PROP.I.12", layer_nine_ids)
        self.assertIs(PROPOSITIONS["PROP.I.12"], proposition_i_12)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.12"](
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    Point(2.0, 2.0),
                )
            ),
            10,
        )

    def test_catalog_includes_common_notion_two_and_proposition_i_13(self):
        graph = build_elements_graph()
        common_notion = graph.get_node("CN.2")
        proposition = graph.get_node("PROP.I.13")

        self.assertEqual(common_notion.kind, NodeKind.COMMON_NOTION)
        self.assertEqual(common_notion.title, "C.N. 2")
        self.assertEqual(
            common_notion.statement,
            "If equals be added to equals, the wholes are equal.",
        )
        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.13")
        self.assertEqual(
            proposition.statement,
            "If a straight line set up on another straight line makes angles, "
            "it makes either two right angles or angles equal to two right "
            "angles.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.13")),
            ("DEF.10", "CN.1", "CN.2", "PROP.I.11"),
        )
        self.assertEqual(graph.level_of("PROP.I.13"), 8)
        layer_eight_ids = {node.id for node in graph.layers()[8]}
        self.assertIn("PROP.I.13", layer_eight_ids)
        self.assertIs(PROPOSITIONS["PROP.I.13"], proposition_i_13)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.13"](
                    Point(1.0, 2.0),
                    Point(2.0, 0.0),
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                )
            ),
            7,
        )

    def test_catalog_includes_proposition_i_14(self):
        graph = build_elements_graph()
        proposition = graph.get_node("PROP.I.14")

        self.assertEqual(proposition.kind, NodeKind.PROPOSITION)
        self.assertEqual(proposition.title, "Prop. I.14")
        self.assertEqual(
            proposition.statement,
            "If two straight lines stand on opposite sides of a straight line "
            "and make adjacent angles equal to two right angles, they are in "
            "one straight line.",
        )
        self.assertEqual(
            tuple(node.id for node in graph.dependencies_of("PROP.I.14")),
            ("POST.4", "CN.1", "CN.3", "CN.5", "PROP.I.13"),
        )
        self.assertEqual(graph.level_of("PROP.I.14"), 9)
        layer_nine_ids = {node.id for node in graph.layers()[9]}
        self.assertIn("PROP.I.14", layer_nine_ids)
        self.assertIs(PROPOSITIONS["PROP.I.14"], proposition_i_14)
        self.assertEqual(
            len(
                PROPOSITIONS["PROP.I.14"](
                    Point(0.0, 0.0),
                    Point(2.0, 0.0),
                    Point(2.0, 3.0),
                    Point(2.0, -3.0),
                )
            ),
            7,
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
                "PROP.I.3",
                "CN.4",
                "PROP.I.4",
                "PROP.I.5",
                "CN.5",
                "PROP.I.6",
                "PROP.I.7",
                "PROP.I.8",
                "PROP.I.9",
                "PROP.I.10",
                "DEF.10",
                "PROP.I.11",
                "PROP.I.12",
                "CN.2",
                "PROP.I.13",
                "PROP.I.14",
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
