from math_framework.geometry import Line, Point, Circle, Segment
from math_framework.tolerance import is_close

def postulate_1(p1: Point, p2: Point) -> Segment:
    """Construct the straight line segment connecting two distinct points."""
    return Segment(p1, p2)

def postulate_2(segment: Segment) -> Line:
    """Construct a straight line that extends indefinitely through two distinct points."""
    return Line.from_segment(segment)

def postulate_3(center: Point, radius: float) -> Circle:
    """Construct a circle with a given center and radius."""
    return Circle(center, radius)