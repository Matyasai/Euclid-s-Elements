import math

from math_framework.geometry import Circle, Line, Point
from math_framework.tolerance import is_close


def intersect_line_circle(line: Line, circle: Circle) -> list[Point]:
    """Return zero, one, or two points where a line meets a circle.

    Tangency is checked with the shared linear-distance tolerance before
    disjointness, matching the scale behavior used for circle intersections.
    """
    center = circle.center
    signed_dist = line.a * center.x + line.b * center.y + line.c
    foot_x = center.x - line.a * signed_dist
    foot_y = center.y - line.b * signed_dist
    dist = abs(signed_dist)
    radius = circle.radius

    if is_close(dist, radius):
        return [Point(foot_x, foot_y)]
    if dist > radius:
        return []

    offset = math.sqrt(max(0.0, (radius - dist) * (radius + dist)))
    direction_x, direction_y = -line.b, line.a
    return [
        Point(
            foot_x + direction_x * offset,
            foot_y + direction_y * offset,
        ),
        Point(
            foot_x - direction_x * offset,
            foot_y - direction_y * offset,
        ),
    ]


def intersect_circles(c1: Circle, c2: Circle) -> list[Point]:
    """Return the distinct intersection points of two circles.

    The result contains no points for disjoint circles, one point for tangent
    circles, or two points when the circles cross. Identical circles have
    infinitely many intersections and raise ``ValueError``.
    """
    if c1 == c2:
        raise ValueError("Identical circles have infinite intersections.")

    center1, center2 = c1.center, c2.center
    dx = center2.x - center1.x
    dy = center2.y - center1.y
    distance = center1.distance_to(center2)

    if is_close(distance, 0.0):
        return []

    radius1, radius2 = c1.radius, c2.radius
    sum_radii = radius1 + radius2
    diff_radii = abs(radius1 - radius2)

    if is_close(distance, sum_radii):
        t = radius1 / distance
        return [Point(center1.x + t * dx, center1.y + t * dy)]

    if is_close(distance, diff_radii):
        along = radius1 if radius1 >= radius2 else -radius1
        return [
            Point(
                center1.x + along * dx / distance,
                center1.y + along * dy / distance,
            )
        ]

    if distance > sum_radii or distance < diff_radii:
        return []

    along = (
        distance * distance + radius1 * radius1 - radius2 * radius2
    ) / (2 * distance)
    height = math.sqrt(max(0.0, radius1 * radius1 - along * along))

    base_x = center1.x + along * dx / distance
    base_y = center1.y + along * dy / distance
    offset_x = -dy * height / distance
    offset_y = dx * height / distance
    return [
        Point(base_x + offset_x, base_y + offset_y),
        Point(base_x - offset_x, base_y - offset_y),
    ]