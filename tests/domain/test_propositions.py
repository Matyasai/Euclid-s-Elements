import math
import unittest

from domain.propositions import ProofStep, proposition_i_1, proposition_i_2
from math_framework.geometry import Circle, Line, Point, Segment, Triangle


class TestPropositionI1(unittest.TestCase):
    def test_constructs_equilateral_triangle_and_returns_proof_steps(self):
        first = Point(0.0, 0.0)
        second = Point(2.0, 0.0)

        steps = proposition_i_1(first, second)

        self.assertEqual(len(steps), 7)
        self.assertTrue(all(isinstance(step, ProofStep) for step in steps))
        self.assertEqual([step.step_number for step in steps], list(range(1, 8)))
        self.assertEqual(steps[0].elements, (Segment(first, second),))
        self.assertEqual(steps[1].elements, (Circle(first, 2.0),))
        self.assertEqual(steps[2].elements, (Circle(second, 2.0),))

        intersection = steps[3].elements[0]
        self.assertIsInstance(intersection, Point)
        self.assertAlmostEqual(intersection.x, 1.0)
        self.assertAlmostEqual(intersection.y, math.sqrt(3.0))
        self.assertEqual(steps[4].elements, (Segment(first, intersection),))
        self.assertEqual(steps[5].elements, (Segment(second, intersection),))
        self.assertIsInstance(steps[6].elements[0], Triangle)
        self.assertTrue(steps[6].elements[0].is_equilateral)

    def test_choose_second_selects_the_other_circle_intersection(self):
        first = Point(0.0, 0.0)
        second = Point(2.0, 0.0)

        steps = proposition_i_1(first, second, choose_second=True)

        intersection = steps[3].elements[0]
        self.assertIsInstance(intersection, Point)
        self.assertAlmostEqual(intersection.x, 1.0)
        self.assertAlmostEqual(intersection.y, -math.sqrt(3.0))
        self.assertTrue(steps[6].elements[0].is_equilateral)

    def test_rejects_a_zero_length_segment(self):
        point = Point(1.0, 2.0)

        with self.assertRaises(ValueError):
            proposition_i_1(point, point)


class TestPropositionI2(unittest.TestCase):
    def assert_copied_segment(
        self,
        a: Point,
        b: Point,
        c: Point,
        *,
        choose_second: bool = False,
    ) -> list[ProofStep]:
        """Check the final segment length and its forward ray orientation."""
        steps = proposition_i_2(a, b, c, choose_second=choose_second)
        self.assertEqual(len(steps), 10)

        copied_segment = steps[-1].elements[0]
        self.assertIsInstance(copied_segment, Segment)
        self.assertAlmostEqual(copied_segment.length, Segment(b, c).length)

        d = steps[2].elements[0]
        point_l = steps[8].elements[0]
        direction_x, direction_y = a.x - d.x, a.y - d.y
        self.assertGreater(
            (point_l.x - a.x) * direction_x
            + (point_l.y - a.y) * direction_y,
            0.0,
        )
        return steps

    def test_copies_segment_and_returns_ordered_proof(self):
        a = Point(0.0, 0.0)
        b = Point(2.0, 0.0)
        c = Point(2.0, 1.5)

        steps = self.assert_copied_segment(a, b, c)

        self.assertEqual([step.step_number for step in steps], list(range(1, 11)))
        self.assertEqual(steps[0].description, "Given point A and segment BC.")
        self.assertEqual(steps[-1].justification,
                         "Postulate 1, Def. 15, Def. 20, C.N. 3, C.N. 1")
        self.assertIsInstance(steps[4].elements[0], Line)
        self.assertIsInstance(steps[7].elements[0], Line)

    def test_handles_given_segment_shorter_equal_or_longer_than_ab(self):
        a = Point(0.0, 0.0)
        b = Point(2.0, 0.0)

        for length in (0.75, 2.0, 3.5):
            with self.subTest(given_length=length):
                self.assert_copied_segment(a, b, Point(2.0, length))

    def test_choose_second_uses_the_other_equilateral_vertex(self):
        steps = self.assert_copied_segment(
            Point(0.0, 0.0),
            Point(2.0, 0.0),
            Point(2.0, 1.5),
            choose_second=True,
        )

        vertex_d = steps[2].elements[0]
        self.assertLess(vertex_d.y, 0.0)

    def test_accepts_collinear_given_points(self):
        self.assert_copied_segment(
            Point(0.0, 0.0),
            Point(2.0, 0.0),
            Point(5.0, 0.0),
        )

    def test_rejects_coincident_or_tolerance_equal_a_and_b(self):
        for a, b in (
            (Point(0.0, 0.0), Point(0.0, 0.0)),
            (Point(0.0, 0.0), Point(5e-10, 0.0)),
        ):
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                proposition_i_2(a, b, Point(2.0, 1.0))

    def test_rejects_coincident_or_tolerance_equal_b_and_c(self):
        a = Point(0.0, 0.0)
        b = Point(2.0, 0.0)

        for c in (Point(2.0, 0.0), Point(2.0 + 5e-10, 0.0)):
            with self.subTest(c=c), self.assertRaises(ValueError):
                proposition_i_2(a, b, c)


if __name__ == "__main__":
    unittest.main()
