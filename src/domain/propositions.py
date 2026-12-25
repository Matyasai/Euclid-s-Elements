from dataclasses import dataclass

from math_framework.geometry import Circle, Point, Segment, Triangle
from math_framework.intersections import intersect_circles
from .postulates import postulate_1, postulate_3


@dataclass(frozen=True)
class ProofStep:
    """Represent a single step in a geometric proof animation."""

    step_number: int
    description: str
    justification: str
    elements: tuple[Point | Segment | Circle | Triangle, ...]


def proposition_i_1(
    a: Point,
    b: Point,
    *,
    choose_second: bool = False,
) -> list[ProofStep]:
    """Construct an equilateral triangle on a given finite segment AB."""
    ab = postulate_1(a, b)
    radius = ab.length
    circle_a = postulate_3(a, radius)
    circle_b = postulate_3(b, radius)

    intersections = intersect_circles(circle_a, circle_b)
    c = intersections[1 if choose_second else 0]

    ac = postulate_1(a, c)
    bc = postulate_1(b, c)
    triangle = Triangle(a, b, c)

    return [
        ProofStep(1, "Draw segment AB.", "Postulate 1", (ab,)),
        ProofStep(
            2,
            "Draw a circle centered at A with radius AB.",
            "Postulate 3",
            (circle_a,),
        ),
        ProofStep(
            3,
            "Draw a circle centered at B with radius BA.",
            "Postulate 3",
            (circle_b,),
        ),
        ProofStep(
            4,
            "Mark intersection point C of the two circles.",
            "Circle-circle intersection (implicit in Euclid)",
            (c,),
        ),
        ProofStep(5, "Draw segment AC.", "Postulate 1", (ac,)),
        ProofStep(6, "Draw segment BC.", "Postulate 1", (bc,)),
        ProofStep(
            7,
            "Since AC = AB and BC = AB (radii), AC = BC; ABC is equilateral.",
            "Def. 15, Common Notion 1, Def. 20",
            (triangle,),
        ),
    ]
