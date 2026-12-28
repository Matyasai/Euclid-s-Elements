import math
import unittest

from math_framework.geometry import Angle, Circle, Line, Point, Segment, Triangle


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


class TestLine(unittest.TestCase):
    def test_coefficients_are_normalized_and_repr_and_str(self):
        line = Line(3.0, 4.0, -10.0)

        self.assertAlmostEqual(line.a, 0.6)
        self.assertAlmostEqual(line.b, 0.8)
        self.assertAlmostEqual(line.c, -2.0)
        self.assertEqual(repr(line), "Line(0.6, 0.8, -2.0)")
        self.assertEqual(str(line), "0.6x + 0.8y + -2.0 = 0")

    def test_coefficients_use_a_canonical_sign(self):
        self.assertEqual(Line(3.0, 4.0, -10.0), Line(-3.0, -4.0, 10.0))

        vertical = Line(0.0, -2.0, 4.0)
        self.assertEqual(vertical.a, 0.0)
        self.assertEqual(vertical.b, 1.0)
        self.assertEqual(vertical.c, -2.0)

    def test_zero_direction_coefficients_are_rejected(self):
        with self.assertRaises(ValueError):
            Line(0.0, 0.0, 1.0)

    def test_equality_compares_lines_and_rejects_other_types(self):
        self.assertEqual(Line(1.0, 1.0, -2.0), Line(-2.0, -2.0, 4.0))
        self.assertNotEqual(Line(1.0, 1.0, -2.0), Line(1.0, 1.0, -3.0))
        self.assertNotEqual(Line(1.0, 1.0, -2.0), object())

    def test_from_points_and_rejects_identical_points(self):
        line = Line.from_points(Point(0.0, 2.0), Point(3.0, 2.0))

        self.assertEqual(line, Line(0.0, 1.0, -2.0))
        with self.assertRaises(ValueError):
            Line.from_points(Point(1.0, 1.0), Point(1.0, 1.0))

    def test_from_segment(self):
        segment = Segment(Point(0.0, 0.0), Point(0.0, 2.0))

        self.assertEqual(Line.from_segment(segment), Line(1.0, 0.0, 0.0))

    def test_distance_to_point(self):
        line = Line(0.0, 1.0, -2.0)

        self.assertEqual(line.distance_to_point(Point(1.0, 5.0)), 3.0)
        self.assertEqual(line.distance_to_point(Point(1.0, 2.0)), 0.0)

    def test_intersection_with_intersecting_lines(self):
        vertical = Line(1.0, 0.0, -2.0)
        horizontal = Line(0.0, 1.0, -3.0)

        self.assertEqual(vertical.intersection_with(horizontal), Point(2.0, 3.0))

    def test_intersection_with_parallel_and_coincident_lines(self):
        line = Line(0.0, 1.0, -2.0)

        self.assertIsNone(line.intersection_with(Line(0.0, 1.0, -5.0)))
        self.assertIsNone(line.intersection_with(Line(0.0, -2.0, 4.0)))

    def test_is_parallel_to_distinguishes_parallel_and_nonparallel_lines(self):
        line = Line(0.0, 1.0, -2.0)

        self.assertTrue(line.is_parallel_to(Line(0.0, 1.0, -5.0)))
        self.assertFalse(line.is_parallel_to(Line(1.0, 0.0, -2.0)))
        self.assertFalse(line.is_parallel_to(Line(0.0, 1.0, -2.0)))

    def test_is_perpendicular_to(self):
        horizontal = Line(0.0, 1.0, -2.0)
        vertical = Line(1.0, 0.0, -3.0)
        other_horizontal = Line(0.0, 1.0, -5.0)

        self.assertTrue(horizontal.is_perpendicular_to(vertical))
        self.assertFalse(horizontal.is_perpendicular_to(other_horizontal))


class TestAngle(unittest.TestCase):
    def test_points_vertex_and_right_angle_measure(self):
        first = Point(1.0, 0.0)
        vertex = Point(0.0, 0.0)
        second = Point(0.0, 1.0)
        angle = Angle(first, vertex, second)

        self.assertIs(angle.p1, first)
        self.assertIs(angle.vertex, vertex)
        self.assertIs(angle.p2, second)
        self.assertAlmostEqual(angle.measure, math.pi / 2)
        self.assertTrue(angle.is_right_angle)
        self.assertFalse(angle.is_acute_angle)
        self.assertFalse(angle.is_obtuse_angle)

    def test_acute_and_obtuse_angle_classification(self):
        vertex = Point(0.0, 0.0)
        acute = Angle(Point(1.0, 0.0), vertex, Point(1.0, 1.0))
        obtuse = Angle(Point(1.0, 0.0), vertex, Point(-1.0, 1.0))

        self.assertAlmostEqual(acute.measure, math.pi / 4)
        self.assertTrue(acute.is_acute_angle)
        self.assertFalse(acute.is_obtuse_angle)
        self.assertAlmostEqual(obtuse.measure, 3 * math.pi / 4)
        self.assertTrue(obtuse.is_obtuse_angle)
        self.assertFalse(obtuse.is_acute_angle)

    def test_equality_compares_angle_measure(self):
        vertex = Point(0.0, 0.0)
        right_angle = Angle(Point(1.0, 0.0), vertex, Point(0.0, 1.0))
        same_measure = Angle(Point(2.0, 0.0), vertex, Point(0.0, 3.0))
        acute_angle = Angle(Point(1.0, 0.0), vertex, Point(1.0, 1.0))

        self.assertEqual(right_angle, same_measure)
        self.assertNotEqual(right_angle, acute_angle)
        self.assertNotEqual(right_angle, object())

    def test_rejects_vertex_equal_to_either_point(self):
        vertex = Point(0.0, 0.0)

        with self.assertRaises(ValueError):
            Angle(vertex, vertex, Point(1.0, 0.0))
        with self.assertRaises(ValueError):
            Angle(Point(1.0, 0.0), vertex, vertex)

    def test_rejects_zero_and_straight_angles(self):
        vertex = Point(0.0, 0.0)

        with self.assertRaises(ValueError):
            Angle(Point(1.0, 0.0), vertex, Point(2.0, 0.0))
        with self.assertRaises(ValueError):
            Angle(Point(1.0, 0.0), vertex, Point(-1.0, 0.0))


class TestTriangle(unittest.TestCase):
    def test_vertices_angles_and_sides(self):
        first = Point(0.0, 0.0)
        second = Point(3.0, 0.0)
        third = Point(0.0, 4.0)
        triangle = Triangle(first, second, third)

        self.assertEqual(triangle.vertices, (first, second, third))
        self.assertEqual(len(triangle.angles), 3)
        self.assertAlmostEqual(triangle.angles[0].measure, math.pi / 2)
        self.assertAlmostEqual(
            sum(angle.measure for angle in triangle.angles), math.pi
        )
        self.assertEqual(
            tuple(side.length for side in triangle.sides), (3.0, 5.0, 4.0)
        )

    def test_perimeter_and_area(self):
        triangle = Triangle(Point(0.0, 0.0), Point(3.0, 0.0), Point(0.0, 4.0))

        self.assertAlmostEqual(triangle.perimeter, 12.0)
        self.assertAlmostEqual(triangle.area, 6.0)

    def test_rejects_repeated_and_collinear_vertices(self):
        first = Point(0.0, 0.0)

        with self.assertRaises(ValueError):
            Triangle(first, first, Point(0.0, 1.0))
        with self.assertRaises(ValueError):
            Triangle(first, Point(1.0, 0.0), Point(2.0, 0.0))

    def test_triangle_classifications(self):
        scalene = Triangle(Point(0.0, 0.0), Point(3.0, 0.0), Point(0.0, 4.0))
        isosceles = Triangle(Point(0.0, 0.0), Point(2.0, 0.0), Point(0.0, 2.0))
        equilateral = Triangle(
            Point(0.0, 0.0), Point(2.0, 0.0), Point(1.0, math.sqrt(3.0))
        )

        self.assertFalse(scalene.is_equilateral)
        self.assertFalse(scalene.is_isosceles)
        self.assertFalse(isosceles.is_equilateral)
        self.assertTrue(isosceles.is_isosceles)
        self.assertTrue(equilateral.is_equilateral)
        self.assertTrue(equilateral.is_isosceles)

    def test_is_congruent_for_identical_translated_rotated_and_reflected(self):
        triangle = Triangle(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
        )
        translated = Triangle(
            Point(5.0, -3.0),
            Point(8.0, -3.0),
            Point(6.0, -1.0),
        )
        rotated = Triangle(
            Point(2.0, 4.0),
            Point(2.0, 7.0),
            Point(0.0, 5.0),
        )
        reflected = Triangle(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, -2.0),
        )

        for other in (triangle, translated, rotated, reflected):
            with self.subTest(other=other.vertices):
                self.assertTrue(triangle.is_congruent(other))

    def test_is_congruent_ignores_vertex_order_and_rejects_different_sides(self):
        triangle = Triangle(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
        )
        reordered = Triangle(
            Point(1.0, 2.0),
            Point(0.0, 0.0),
            Point(3.0, 0.0),
        )
        different = Triangle(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 3.0),
        )

        self.assertTrue(triangle.is_congruent(reordered))
        self.assertFalse(triangle.is_congruent(different))

    def test_is_congruent_supports_small_scale_triangles(self):
        scale = 1e-5
        triangle = Triangle(
            Point(0.0, 0.0),
            Point(3.0 * scale, 0.0),
            Point(scale, 2.0 * scale),
        )
        translated = Triangle(
            Point(5.0, -3.0),
            Point(5.0 + 3.0 * scale, -3.0),
            Point(5.0 + scale, -3.0 + 2.0 * scale),
        )

        self.assertTrue(triangle.is_congruent(translated))

    def test_equality_ignores_vertex_order(self):
        first = Triangle(Point(0.0, 0.0), Point(3.0, 0.0), Point(0.0, 4.0))
        reordered = Triangle(Point(0.0, 4.0), Point(0.0, 0.0), Point(3.0, 0.0))
        different = Triangle(Point(0.0, 0.0), Point(3.0, 0.0), Point(0.0, 5.0))

        self.assertEqual(first, reordered)
        self.assertNotEqual(first, different)
        self.assertNotEqual(first, object())


if __name__ == "__main__":
    unittest.main()