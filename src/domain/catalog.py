from collections.abc import Callable

from .dag import DependencyGraph, ElementNode, NodeKind
from .propositions import (
    ProofStep,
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


PROPOSITIONS: dict[str, Callable[..., list[ProofStep]]] = {
    "PROP.I.1": proposition_i_1,
    "PROP.I.2": proposition_i_2,
    "PROP.I.3": proposition_i_3,
    "PROP.I.4": proposition_i_4,
    "PROP.I.5": proposition_i_5,
    "PROP.I.6": proposition_i_6,
    "PROP.I.7": proposition_i_7,
    "PROP.I.8": proposition_i_8,
    "PROP.I.9": proposition_i_9,
    "PROP.I.10": proposition_i_10,
    "PROP.I.11": proposition_i_11,
    "PROP.I.12": proposition_i_12,
    "PROP.I.13": proposition_i_13,
    "PROP.I.14": proposition_i_14,
}


def build_elements_graph() -> DependencyGraph:
    """Build the initial dependency graph through Proposition I.14."""
    nodes = (
        ElementNode("DEF.15", "Def. 15", NodeKind.DEFINITION, "A circle is a plane figure contained by one line such that all straight lines falling upon it from one point are equal."),
        ElementNode("DEF.20", "Def. 20", NodeKind.DEFINITION, "An equilateral triangle has three equal sides."),
        ElementNode(
            "DEF.10",
            "Def. 10",
            NodeKind.DEFINITION,
            "When a straight line set up on a straight line makes the adjacent "
            "angles equal to one another, each of the equal angles is right.",
        ),
        ElementNode("POST.1", "Post. 1", NodeKind.POSTULATE, "Draw a straight line from any point to any point."),
        ElementNode("POST.2", "Post. 2", NodeKind.POSTULATE, "Produce a finite straight line continuously in a straight line."),
        ElementNode("POST.3", "Post. 3", NodeKind.POSTULATE, "Describe a circle with any center and distance."),
        ElementNode("POST.4", "Post. 4", NodeKind.POSTULATE, "All right angles are equal to one another."),
        ElementNode("POST.5", "Post. 5", NodeKind.POSTULATE, "The parallel postulate."),
        ElementNode("CN.1", "C.N. 1", NodeKind.COMMON_NOTION, "Things which are equal to the same thing are also equal to one another."),
        ElementNode(
            "CN.3",
            "C.N. 3",
            NodeKind.COMMON_NOTION,
            "If equals be subtracted from equals, the remainders are equal.",
        ),
        ElementNode(
            "CN.2",
            "C.N. 2",
            NodeKind.COMMON_NOTION,
            "If equals be added to equals, the wholes are equal.",
        ),
        ElementNode(
            "CN.5",
            "C.N. 5",
            NodeKind.COMMON_NOTION,
            "The whole is greater than the part.",
        ),
        ElementNode(
            "PROP.I.1",
            "Prop. I.1",
            NodeKind.PROPOSITION,
            "On a given finite straight line, construct an equilateral triangle.",
            dependencies=("DEF.15", "DEF.20", "POST.1", "POST.3", "CN.1"),
        ),
        ElementNode(
            "PROP.I.2",
            "Prop. I.2",
            NodeKind.PROPOSITION,
            "Place a straight line equal to a given straight line with one end "
            "at a given point.",
            dependencies=(
                "DEF.15",
                "DEF.20",
                "POST.1",
                "POST.2",
                "POST.3",
                "CN.1",
                "CN.3",
                "PROP.I.1",
            ),
        ),
        ElementNode(
            "PROP.I.3",
            "Prop. I.3",
            NodeKind.PROPOSITION,
            "Given two unequal straight lines, cut off from the greater a "
            "straight line equal to the less.",
            dependencies=("DEF.15", "POST.3", "CN.1", "PROP.I.2"),
        ),
        ElementNode(
            "CN.4",
            "C.N. 4",
            NodeKind.COMMON_NOTION,
            "Things which coincide with one another are equal to one another.",
        ),
        ElementNode(
            "PROP.I.4",
            "Prop. I.4",
            NodeKind.PROPOSITION,
            "If two triangles have two sides equal to two sides respectively, "
            "and have the angles contained by the equal straight lines equal, "
            "they also have the base equal to the base, the triangle equal to "
            "the triangle, and the remaining angles equal to the remaining "
            "angles respectively.",
            dependencies=("CN.4",),
        ),
        ElementNode(
            "PROP.I.5",
            "Prop. I.5",
            NodeKind.PROPOSITION,
            "In isosceles triangles the angles at the base are equal to one "
            "another, and, if the equal straight lines be produced further, "
            "the angles under the base will be equal to one another.",
            dependencies=(
                "POST.1",
                "POST.2",
                "CN.3",
                "PROP.I.3",
                "PROP.I.4",
            ),
        ),
        ElementNode(
            "PROP.I.6",
            "Prop. I.6",
            NodeKind.PROPOSITION,
            "If in a triangle two angles be equal to one another, the sides "
            "which subtend the equal angles are equal to one another.",
            dependencies=("POST.1", "CN.5", "PROP.I.3", "PROP.I.4"),
        ),
        ElementNode(
            "PROP.I.7",
            "Prop. I.7",
            NodeKind.PROPOSITION,
            "Given two straight lines constructed on one side of a straight "
            "line from its extremities, there cannot be another pair of "
            "straight lines on the same side meeting at another point.",
            dependencies=("POST.1", "CN.5", "PROP.I.5"),
        ),
        ElementNode(
            "PROP.I.8",
            "Prop. I.8",
            NodeKind.PROPOSITION,
            "If two triangles have the two sides equal to two sides "
            "respectively and also have the base equal to the base, they "
            "have the same angles contained by the equal straight lines.",
            dependencies=("CN.4", "PROP.I.7"),
        ),
        ElementNode(
            "PROP.I.9",
            "Prop. I.9",
            NodeKind.PROPOSITION,
            "Bisect a given rectilineal angle.",
            dependencies=("DEF.20", "POST.1", "PROP.I.1", "PROP.I.3", "PROP.I.8"),
        ),
        ElementNode(
            "PROP.I.10",
            "Prop. I.10",
            NodeKind.PROPOSITION,
            "Bisect a given finite straight line.",
            dependencies=("DEF.20", "POST.1", "PROP.I.1", "PROP.I.4", "PROP.I.9"),
        ),
        ElementNode(
            "PROP.I.11",
            "Prop. I.11",
            NodeKind.PROPOSITION,
            "Draw a straight line at right angles to a given straight line "
            "from a given point on it.",
            dependencies=("DEF.10", "DEF.20", "POST.1", "PROP.I.1", "PROP.I.3", "PROP.I.8"),
        ),
        ElementNode(
            "PROP.I.12",
            "Prop. I.12",
            NodeKind.PROPOSITION,
            "To a given infinite straight line, from a given point which is "
            "not on it, to draw a perpendicular straight line.",
            dependencies=(
                "DEF.10",
                "DEF.15",
                "POST.1",
                "POST.3",
                "PROP.I.8",
                "PROP.I.10",
            ),
        ),
        ElementNode(
            "PROP.I.13",
            "Prop. I.13",
            NodeKind.PROPOSITION,
            "If a straight line set up on another straight line makes angles, "
            "it makes either two right angles or angles equal to two right "
            "angles.",
            dependencies=("DEF.10", "CN.1", "CN.2", "PROP.I.11"),
        ),
        ElementNode(
            "PROP.I.14",
            "Prop. I.14",
            NodeKind.PROPOSITION,
            "If two straight lines stand on opposite sides of a straight line "
            "and make adjacent angles equal to two right angles, they are in "
            "one straight line.",
            dependencies=("POST.4", "CN.1", "CN.3", "CN.5", "PROP.I.13"),
        ),
    )
    return DependencyGraph(nodes)
