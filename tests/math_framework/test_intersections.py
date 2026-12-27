import math
import unittest

from math_framework.geometry import Circle, Line, Point
from math_framework.intersections import (
    intersect_circles,
    intersect_line_circle,
)


class TestIntersectLineCircle(unittest.TestCase):
    def test_horizontal_and_vertical_secants(self):
        circle = Circle(Point(0.0, 0.0), 2.0)

        horizontal = intersect_line_circle(Line(0.0, 1.0, -1.0), circle)
        vertical = intersect_line_circle(Line(1.0, 0.0, -1.0), circle)

        self.assertEqual(
            horizontal, [Point(-math.sqrt(3.0), 1.0), Point(math.sqrt(3.0), 1.0)]
        )
        self.assertEqual(
            vertical, [Point(1.0, math.sqrt(3.0)), Point(1.0, -math.sqrt(3.0))]
        )

    def test_diagonal_secant(self):
        intersections = intersect_line_circle(
            Line(1.0, -1.0, 0.0),
            Circle(Point(0.0, 0.0), math.sqrt(2.0)),
        )

        self.assertEqual(intersections, [Point(1.0, 1.0), Point(-1.0, -1.0)])

    def test_tangent_and_tangent_within_tolerance(self):
        circle = Circle(Point(0.0, 0.0), 1.0)

        self.assertEqual(
            intersect_line_circle(Line(0.0, 1.0, -1.0), circle),
            [Point(0.0, 1.0)],
        )
        self.assertEqual(
            intersect_line_circle(Line(0.0, 1.0, -1.0 - 5e-10), circle),
            [Point(0.0, 1.0 + 5e-10)],
        )

    def test_disjoint_line_has_no_intersections(self):
        intersections = intersect_line_circle(
            Line(0.0, 1.0, -1.0 - 2e-9),
            Circle(Point(0.0, 0.0), 1.0),
        )

        self.assertEqual(intersections, [])

    def test_line_through_circle_center_has_opposite_intersections(self):
        intersections = intersect_line_circle(
            Line(1.0, 1.0, 1.0),
            Circle(Point(1.0, -2.0), 3.0),
        )

        self.assertEqual(len(intersections), 2)
        self.assertAlmostEqual(intersections[0].distance_to(Point(1.0, -2.0)), 3.0)
        self.assertAlmostEqual(intersections[1].distance_to(Point(1.0, -2.0)), 3.0)
        self.assertAlmostEqual(
            (intersections[0].x - 1.0) + (intersections[1].x - 1.0),
            0.0,
        )
        self.assertAlmostEqual(
            (intersections[0].y + 2.0) + (intersections[1].y + 2.0),
            0.0,
        )

    def test_small_and_large_scale_secants(self):
        small = intersect_line_circle(
            Line(0.0, 1.0, -5e-7),
            Circle(Point(0.0, 0.0), 1e-6),
        )
        large = intersect_line_circle(
            Line(0.0, 1.0, -5e8),
            Circle(Point(0.0, 0.0), 1e9),
        )

        self.assertEqual(len(small), 2)
        self.assertAlmostEqual(abs(small[0].x), math.sqrt(0.75) * 1e-6)
        self.assertEqual(len(large), 2)
        self.assertAlmostEqual(abs(large[0].x), math.sqrt(0.75) * 1e9)


class TestIntersectCircles(unittest.TestCase):
    def test_disjoint_and_contained_circles_have_no_intersections(self):
        origin = Point(0.0, 0.0)

        self.assertEqual(
            intersect_circles(Circle(origin, 1.0), Circle(Point(3.0, 0.0), 1.0)),
            [],
        )
        self.assertEqual(
            intersect_circles(Circle(origin, 3.0), Circle(Point(1.0, 0.0), 1.0)),
            [],
        )

    def test_concentric_circles_with_different_radii_have_no_intersections(self):
        center = Point(2.0, -1.0)

        self.assertEqual(
            intersect_circles(Circle(center, 2.0), Circle(center, 1.0)),
            [],
        )

    def test_external_tangency_returns_one_intersection(self):
        intersections = intersect_circles(
            Circle(Point(0.0, 0.0), 1.0),
            Circle(Point(2.0, 0.0), 1.0),
        )

        self.assertEqual(intersections, [Point(1.0, 0.0)])

    def test_internal_tangency_returns_one_intersection(self):
        intersections = intersect_circles(
            Circle(Point(0.0, 0.0), 2.0),
            Circle(Point(1.0, 0.0), 1.0),
        )

        self.assertEqual(intersections, [Point(2.0, 0.0)])

    def test_two_intersections_for_equal_radius_circles(self):
        intersections = intersect_circles(
            Circle(Point(0.0, 0.0), 1.0),
            Circle(Point(1.0, 0.0), 1.0),
        )

        self.assertEqual(len(intersections), 2)
        self.assertAlmostEqual(intersections[0].x, 0.5)
        self.assertAlmostEqual(intersections[1].x, 0.5)
        self.assertAlmostEqual(abs(intersections[0].y), math.sqrt(0.75))
        self.assertAlmostEqual(abs(intersections[1].y), math.sqrt(0.75))
        self.assertAlmostEqual(intersections[0].y, -intersections[1].y)

    def test_two_intersections_for_different_radii(self):
        intersections = intersect_circles(
            Circle(Point(0.0, 0.0), 5.0),
            Circle(Point(4.0, 0.0), 3.0),
        )

        self.assertEqual(len(intersections), 2)
        self.assertEqual(intersections[0].x, 4.0)
        self.assertEqual(intersections[1].x, 4.0)
        self.assertEqual({point.y for point in intersections}, {-3.0, 3.0})

    def test_two_intersections_for_vertically_aligned_centers(self):
        intersections = intersect_circles(
            Circle(Point(0.0, 0.0), 2.0),
            Circle(Point(0.0, 2.0), 2.0),
        )

        self.assertEqual(len(intersections), 2)
        self.assertEqual({point.x for point in intersections}, {-math.sqrt(3), math.sqrt(3)})
        self.assertEqual(intersections[0].y, 1.0)
        self.assertEqual(intersections[1].y, 1.0)

    def test_identical_circles_raise_value_error(self):
        circle = Circle(Point(1.0, 2.0), 3.0)

        with self.assertRaisesRegex(ValueError, "infinite intersections"):
            intersect_circles(circle, Circle(Point(1.0, 2.0), 3.0))


if __name__ == "__main__":
    unittest.main()
