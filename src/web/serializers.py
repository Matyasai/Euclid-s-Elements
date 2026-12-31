"""Convert domain graph and proof objects into JSON-friendly dictionaries."""

from domain.catalog import PROPOSITIONS
from domain.dag import DependencyGraph
from domain.propositions import ProofStep
from math_framework.geometry import Angle, Circle, Line, Point, Segment, Triangle


PARAMETER_SCHEMAS: dict[str, dict[str, object]] = {
    "PROP.I.1": {"fields": [{"key": "ax", "label": "A x", "default": 0}, {"key": "ay", "label": "A y", "default": 0}, {"key": "bx", "label": "B x", "default": 1}, {"key": "by", "label": "B y", "default": 0}], "points": ["A", "B"], "choose_second": True},
    "PROP.I.2": {"fields": [{"key": "ax", "label": "A x", "default": 0}, {"key": "ay", "label": "A y", "default": 0}, {"key": "bx", "label": "B x", "default": 2}, {"key": "by", "label": "B y", "default": 0}, {"key": "cx", "label": "C x", "default": 2}, {"key": "cy", "label": "C y", "default": 1}], "points": ["A", "B", "C"], "choose_second": True},
    "PROP.I.3": {"fields": [{"key": "ax", "label": "A x", "default": 0}, {"key": "ay", "label": "A y", "default": 0}, {"key": "bx", "label": "B x", "default": 4}, {"key": "by", "label": "B y", "default": 0}, {"key": "cx", "label": "C x", "default": 0}, {"key": "cy", "label": "C y", "default": 2}, {"key": "dx", "label": "D x", "default": 1.5}, {"key": "dy", "label": "D y", "default": 2}], "points": ["A", "B", "C", "D"], "choose_second": True},
}


def _point_fields(ids: tuple[str, ...], defaults: tuple[tuple[float, float], ...]) -> dict[str, object]:
    """Build compact coordinate fields for a proposition."""
    fields: list[dict[str, object]] = []
    for letter, (x, y) in zip(ids, defaults):
        fields.extend(({"key": f"{letter.lower()}x", "label": f"{letter} x", "default": x},
                       {"key": f"{letter.lower()}y", "label": f"{letter} y", "default": y}))
    return {"fields": fields, "points": list(ids), "choose_second": False}


for _id, _letters, _defaults in (
    ("PROP.I.4", ("A", "B", "C", "D", "E", "F"), ((0, 0), (3, 0), (1, 2), (6, 0), (6, 3), (4, 1))),
    ("PROP.I.5", ("A", "B", "C"), ((0, 3), (-2, 0), (2, 0))),
    ("PROP.I.6", ("A", "B", "C"), ((0, 3), (-2, 0), (2, 0))),
    ("PROP.I.7", ("A", "B", "C"), ((0, 0), (4, 0), (1.5, 2.5))),
    ("PROP.I.8", ("A", "B", "C", "D", "E", "F"), ((0, 0), (3, 0), (1, 2), (6, 0), (9, 0), (7, 2))),
    ("PROP.I.9", ("A", "B", "C"), ((0, 0), (3, 0), (1, 2))),
    ("PROP.I.10", ("A", "B"), ((0, 0), (4, 0))),
    ("PROP.I.11", ("A", "B", "C"), ((0, 0), (4, 0), (2, 0))),
    ("PROP.I.12", ("A", "B", "C"), ((0, 0), (4, 0), (2, 2))),
    ("PROP.I.13", ("A", "B", "C", "D"), ((0, 2), (2, 0), (0, 0), (4, 0))),
    ("PROP.I.14", ("A", "B", "C", "D"), ((0, 0), (2, 0), (2, 3), (2, -3))),
):
    PARAMETER_SCHEMAS[_id] = _point_fields(_letters, _defaults)
    if _id in {"PROP.I.10", "PROP.I.11"}:
        PARAMETER_SCHEMAS[_id]["choose_second"] = True


def serialize_graph(graph: DependencyGraph) -> dict[str, object]:
    """Serialize the dependency graph and interactive proposition schemas."""
    layers = [[node.id for node in layer] for layer in graph.layers()]
    nodes: list[dict[str, object]] = []
    for layer_index, layer in enumerate(graph.layers()):
        for node in layer:
            nodes.append({
                "id": node.id,
                "title": node.title,
                "kind": node.kind.value,
                "statement": node.statement,
                "layer": layer_index,
                "dependencies": [item.id for item in graph.dependencies_of(node.id)],
                "dependents": [item.id for item in graph.dependents_of(node.id)],
                "interactive": node.id in PROPOSITIONS,
                "parameters": PARAMETER_SCHEMAS.get(node.id),
            })
    edges = [
        {"source": dependency, "target": node.id}
        for layer in graph.layers()
        for node in layer
        for dependency in node.dependencies
    ]
    return {"nodes": nodes, "layers": layers, "edges": edges}


def _point(point: Point) -> dict[str, float]:
    """Serialize a point."""
    return {"x": point.x, "y": point.y}


def _tone(step: ProofStep) -> str:
    """Infer a lightweight visual tone from step text."""
    text = f"{step.description} {step.justification}".lower()
    if any(word in text for word in ("contradiction", "assum", "hypothetical")):
        return "hypothetical"
    if "conclusion" in text:
        return "conclusion"
    return "normal"


def serialize_proof_steps(steps: list[ProofStep]) -> list[dict[str, object]]:
    """Serialize proof steps and assign stable point labels in encounter order."""
    labels: list[tuple[Point, str]] = []
    label_names = ("A", "B", "C", "D", "E", "F", "G", "H")
    serialized: list[dict[str, object]] = []

    def add_point(point: Point) -> None:
        """Assign a label once to an encountered point."""
        if not any(point == known for known, _ in labels):
            labels.append((point, label_names[len(labels)] if len(labels) < len(label_names) else f"P{len(labels) + 1}"))

    for step in steps:
        elements: list[dict[str, object]] = []
        for shape in step.elements:
            if isinstance(shape, Point):
                add_point(shape)
                elements.append({"kind": "point", **_point(shape), "label": next(name for known, name in labels if known == shape)})
            elif isinstance(shape, Segment):
                for point in shape.points:
                    add_point(point)
                elements.append({"kind": "segment", "p1": _point(shape.points[0]), "p2": _point(shape.points[1]), "length": shape.length})
            elif isinstance(shape, Circle):
                add_point(shape.center)
                elements.append({"kind": "circle", "center": _point(shape.center), "radius": shape.radius})
            elif isinstance(shape, Line):
                elements.append({"kind": "line", "a": shape.a, "b": shape.b, "c": shape.c})
            elif isinstance(shape, Angle):
                elements.append({"kind": "angle", "vertex": _point(shape.vertex), "p1": _point(shape.p1), "p2": _point(shape.p2), "is_right_angle": shape.is_right_angle})
            elif isinstance(shape, Triangle):
                for point in shape.vertices:
                    add_point(point)
                elements.append({"kind": "triangle", "vertices": [_point(point) for point in shape.vertices], "area": shape.area})
        serialized.append({"index": step.step_number, "description": step.description, "justification": step.justification, "tone": _tone(step), "elements": elements})
    return serialized
