from dataclasses import dataclass

from math_framework.geometry import Circle, Line, Point, Segment, Triangle
from math_framework.intersections import intersect_circles, intersect_line_circle

from .postulates import postulate_1, postulate_2, postulate_3


@dataclass(frozen=True)
class ProofStep:
    """Represent a single step in a geometric proof animation."""

    step_number: int
    description: str
    justification: str
    elements: tuple[Point | Segment | Circle | Line | Triangle, ...]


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


def proposition_i_2(
    a: Point,
    b: Point,
    c: Point,
    *,
    choose_second: bool = False,
) -> list[ProofStep]:
    """Place a copy of segment BC with one end at the given point A."""
    bc = postulate_1(b, c)
    triangle_steps = proposition_i_1(a, b, choose_second=choose_second)
    ab = triangle_steps[0].elements[0]
    triangle_abd = triangle_steps[-1].elements[0]
    d = triangle_abd.vertices[2]

    circle_b = postulate_3(b, bc.length)
    line_db = postulate_2(postulate_1(d, b))
    intersections_g = intersect_line_circle(line_db, circle_b)
    g = max(
        intersections_g,
        key=lambda point: (
            (point.x - b.x) * (b.x - d.x)
            + (point.y - b.y) * (b.y - d.y)
        ),
    )

    circle_d = postulate_3(d, d.distance_to(g))
    line_da = postulate_2(postulate_1(d, a))
    intersections_l = intersect_line_circle(line_da, circle_d)
    l = max(
        intersections_l,
        key=lambda point: (
            (point.x - a.x) * (a.x - d.x)
            + (point.y - a.y) * (a.y - d.y)
        ),
    )
    al = postulate_1(a, l)

    return [
        ProofStep(1, "Given point A and segment BC.", "Given", (a, bc)),
        ProofStep(2, "Draw segment AB.", "Postulate 1", (ab,)),
        ProofStep(
            3,
            "Construct equilateral triangle ABD on AB.",
            "Proposition I.1",
            (d, triangle_abd),
        ),
        ProofStep(
            4,
            "Draw a circle centered at B with radius BC.",
            "Postulate 3",
            (circle_b,),
        ),
        ProofStep(
            5,
            "Extend straight line DB indefinitely.",
            "Postulate 2",
            (line_db,),
        ),
        ProofStep(
            6,
            "Mark intersection G on extended ray DB.",
            "Line-circle intersection (implicit in Euclid)",
            (g,),
        ),
        ProofStep(
            7,
            "Draw a circle centered at D with radius DG.",
            "Postulate 3",
            (circle_d,),
        ),
        ProofStep(
            8,
            "Extend straight line DA indefinitely.",
            "Postulate 2",
            (line_da,),
        ),
        ProofStep(
            9,
            "Mark intersection L on extended ray DA.",
            "Line-circle intersection (implicit in Euclid)",
            (l,),
        ),
        ProofStep(
            10,
            "Draw segment AL. Since DL = DG, DA = DB, and BG = BC, "
            "subtracting equals gives AL = BC.",
            "Postulate 1, Def. 15, Def. 20, C.N. 3, C.N. 1",
            (al,),
        ),
    ]
