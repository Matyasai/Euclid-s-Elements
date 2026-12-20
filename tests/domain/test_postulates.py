import unittest

from math_framework.geometry import Circle, Line, Point, Segment
from domain.postulates import postulate_1, postulate_2, postulate_3


class TestPostulate1(unittest.TestCase):
    def test_constructs_segment_between_points(self):
        first = Point(0.0, 0.0)
        second = Point(3.0, 4.0)

        self.assertEqual(postulate_1(first, second), Segment(first, second))

    def test_rejects_identical_points(self):
        point = Point(1.0, 2.0)

        with self.assertRaises(ValueError):
            postulate_1(point, point)


class TestPostulate2(unittest.TestCase):
    def test_constructs_line_through_segment(self):
        segment = Segment(Point(0.0, 0.0), Point(0.0, 2.0))

        self.assertEqual(postulate_2(segment), Line(1.0, 0.0, 0.0))


class TestPostulate3(unittest.TestCase):
    def test_constructs_circle_with_positive_radius(self):
        center = Point(1.0, 2.0)

        circle = postulate_3(center, 3.0)

        self.assertEqual(circle, Circle(center, 3.0))

    def test_rejects_nonpositive_or_near_zero_radius(self):
        center = Point(1.0, 2.0)

        for radius in (-1.0, 0.0, 1e-10):
            with self.subTest(radius=radius), self.assertRaises(ValueError):
                postulate_3(center, radius)


if __name__ == "__main__":
    unittest.main()
