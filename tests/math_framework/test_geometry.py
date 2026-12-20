import math
import unittest

from math_framework.geometry import Circle, Point, Segment


class TestPoint(unittest.TestCase):
    def test_coordinates_and_repr(self):
        point = Point(1.5, -2.0)

        self.assertEqual(point.x, 1.5)
        self.assertEqual(point.y, -2.0)
        self.assertEqual(repr(point), "Point(1.5, -2.0)")

    def test_equality_uses_tolerance_for_both_coordinates(self):
        self.assertEqual(Point(1.0, 2.0), Point(1.0 + 5e-10, 2.0))
        self.assertEqual(Point(1.0, 2.0), Point(1.0, 2.0 - 5e-10))
        self.assertNotEqual(Point(1.0, 2.0), Point(1.0 + 2e-9, 2.0))
        self.assertNotEqual(Point(1.0, 2.0), Point(1.0, 2.0 + 2e-9))
        self.assertNotEqual(Point(1.0, 2.0), object())


class TestCircle(unittest.TestCase):
    def test_properties_and_repr(self):
        center = Point(1.0, 2.0)
        circle = Circle(center, 3.0)

        self.assertIs(circle.center, center)
        self.assertEqual(circle.radius, 3.0)
        self.assertAlmostEqual(circle.circumference, 6 * math.pi)
        self.assertAlmostEqual(circle.area, 9 * math.pi)
        self.assertEqual(repr(circle), "Circle(Point(1.0, 2.0), 3.0)")

    def test_equality_uses_center_and_radius(self):
        self.assertEqual(
            Circle(Point(1.0, 2.0), 3.0),
            Circle(Point(1.0 + 5e-10, 2.0), 3.0 + 5e-10),
        )
        self.assertNotEqual(
            Circle(Point(1.0, 2.0), 3.0),
            Circle(Point(1.0 + 2e-9, 2.0), 3.0),
        )
        self.assertNotEqual(
            Circle(Point(1.0, 2.0), 3.0),
            Circle(Point(1.0, 2.0), 3.0 + 4e-9),
        )
        self.assertNotEqual(Circle(Point(1.0, 2.0), 3.0), object())


class TestSegment(unittest.TestCase):
    def test_points_are_ordered_by_x(self):
        segment = Segment(Point(3.0, 4.0), Point(1.0, 2.0))

        self.assertEqual(segment.points, (Point(1.0, 2.0), Point(3.0, 4.0)))

    def test_vertical_points_are_ordered_by_y(self):
        segment = Segment(Point(2.0, 3.0), Point(2.0, 1.0))

        self.assertEqual(segment.points, (Point(2.0, 1.0), Point(2.0, 3.0)))

    def test_length_and_length_squared(self):
        segment = Segment(Point(0.0, 0.0), Point(3.0, 4.0))

        self.assertEqual(segment.length_squared, 25.0)
        self.assertEqual(segment.length, 5.0)

    def test_equality_is_independent_of_endpoint_order(self):
        first = Segment(Point(0.0, 0.0), Point(3.0, 4.0))
        reversed_endpoints = Segment(Point(3.0, 4.0), Point(0.0, 0.0))

        self.assertEqual(first, reversed_endpoints)
        self.assertNotEqual(first, Segment(Point(0.0, 0.0), Point(3.0, 5.0)))
        self.assertNotEqual(first, object())

    def test_repr(self):
        segment = Segment(Point(0.0, 0.0), Point(1.0, 1.0))

        self.assertEqual(
            repr(segment), "Segment(Point(0.0, 0.0), Point(1.0, 1.0))"
        )


if __name__ == "__main__":
    unittest.main()