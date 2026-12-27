from collections.abc import Callable

from .dag import DependencyGraph, ElementNode, NodeKind
from .propositions import ProofStep, proposition_i_1


PROPOSITIONS: dict[str, Callable[..., list[ProofStep]]] = {
    "PROP.I.1": proposition_i_1,
}


def build_elements_graph() -> DependencyGraph:
    """Build the initial dependency graph covering axioms and Prop. I.1."""
    nodes = (
        ElementNode("DEF.15", "Def. 15", NodeKind.DEFINITION, "A circle is a plane figure contained by one line such that all straight lines falling upon it from one point are equal."),
        ElementNode("DEF.20", "Def. 20", NodeKind.DEFINITION, "An equilateral triangle has three equal sides."),
        ElementNode("POST.1", "Post. 1", NodeKind.POSTULATE, "Draw a straight line from any point to any point."),
        ElementNode("POST.2", "Post. 2", NodeKind.POSTULATE, "Produce a finite straight line continuously in a straight line."),
        ElementNode("POST.3", "Post. 3", NodeKind.POSTULATE, "Describe a circle with any center and distance."),
        ElementNode("POST.4", "Post. 4", NodeKind.POSTULATE, "All right angles are equal to one another."),
        ElementNode("POST.5", "Post. 5", NodeKind.POSTULATE, "The parallel postulate."),
        ElementNode("CN.1", "C.N. 1", NodeKind.COMMON_NOTION, "Things which are equal to the same thing are also equal to one another."),
        ElementNode(
            "PROP.I.1",
            "Prop. I.1",
            NodeKind.PROPOSITION,
            "On a given finite straight line, construct an equilateral triangle.",
            dependencies=("DEF.15", "DEF.20", "POST.1", "POST.3", "CN.1"),
        ),
    )
    return DependencyGraph(nodes)
