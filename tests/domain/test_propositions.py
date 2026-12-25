import math
import unittest

from domain.propositions import ProofStep, proposition_i_1
from math_framework.geometry import Circle, Point, Segment, Triangle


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


if __name__ == "__main__":
    unittest.main()
