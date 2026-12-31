import math
import unittest

from domain.propositions import (
    ProofStep,
    proposition_i_1,
    proposition_i_2,
    proposition_i_3,
    proposition_i_4,
    proposition_i_5,
    proposition_i_6,
    proposition_i_7,
    proposition_i_8,
    proposition_i_9,
    proposition_i_10,
    proposition_i_11,
    proposition_i_12,
    proposition_i_13,
    proposition_i_14,
)
from math_framework.geometry import (
    Angle,
    Circle,
    Line,
    Point,
    Segment,
    Triangle,
)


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


class TestPropositionI3(unittest.TestCase):
    def assert_cut_off_segment(
        self,
        a: Point,
        b: Point,
        c: Point,
        d: Point,
        *,
        choose_second: bool = False,
    ) -> list[ProofStep]:
        """Check the copied length and that E lies strictly inside AB."""
        steps = proposition_i_3(
            a, b, c, d, choose_second=choose_second
        )
        self.assertEqual(len(steps), 5)
        ae = steps[-1].elements[0]
        self.assertIsInstance(ae, Segment)
        ab = Segment(a, b)
        cd = Segment(c, d)
        self.assertAlmostEqual(ae.length, cd.length)

        point_e = steps[3].elements[0]
        eb = Segment(point_e, b)
        self.assertAlmostEqual(ae.length + eb.length, ab.length)
        self.assertGreater(ae.length, 0.0)
        self.assertGreater(eb.length, 0.0)
        return steps

    def test_cuts_off_the_lesser_length_and_returns_ordered_steps(self):
        a = Point(0.0, 0.0)
        b = Point(4.0, 0.0)
        c = Point(0.0, 2.0)
        d = Point(1.5, 2.0)

        steps = self.assert_cut_off_segment(a, b, c, d)

        self.assertEqual(
            [step.step_number for step in steps], list(range(1, 6))
        )
        self.assertEqual(steps[0].elements, (Segment(a, b), Segment(c, d)))
        self.assertEqual(steps[1].description,
                         "Place segment AL equal to CD at point A.")
        self.assertEqual(steps[1].elements[0], a)
        self.assertIsInstance(steps[1].elements[1], Segment)
        self.assertIsInstance(steps[2].elements[0], Circle)
        self.assertEqual(steps[4].justification, "Def. 15, C.N. 1")

    def test_cuts_off_a_rotated_segment_from_a_diagonal_greater_segment(self):
        a = Point(1.0, -2.0)
        b = Point(5.0, 4.0)
        c = Point(-3.0, 1.0)
        d = Point(-2.0, 2.0)

        self.assert_cut_off_segment(a, b, c, d)

    def test_handles_target_coinciding_with_first_lesser_endpoint(self):
        a = Point(0.0, 0.0)
        b = Point(4.0, 0.0)
        c = a
        d = Point(0.0, 1.5)

        self.assert_cut_off_segment(a, b, c, d)

    def test_choose_second_preserves_the_cutoff_point_and_length(self):
        points = (
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            Point(0.0, 2.0),
            Point(1.5, 2.0),
        )
        first = self.assert_cut_off_segment(*points)
        second = self.assert_cut_off_segment(*points, choose_second=True)

        self.assertEqual(first[3].elements[0], second[3].elements[0])
        self.assertAlmostEqual(
            first[-1].elements[0].length,
            second[-1].elements[0].length,
        )

    def test_rejects_zero_or_tolerance_equal_greater_segment(self):
        for b in (Point(0.0, 0.0), Point(5e-10, 0.0)):
            with self.subTest(b=b), self.assertRaises(ValueError):
                proposition_i_3(
                    Point(0.0, 0.0),
                    b,
                    Point(0.0, 2.0),
                    Point(1.0, 2.0),
                )

    def test_rejects_zero_or_tolerance_equal_lesser_segment(self):
        c = Point(0.0, 2.0)

        for d in (c, Point(5e-10, 2.0)):
            with self.subTest(d=d), self.assertRaises(ValueError):
                proposition_i_3(
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    c,
                    d,
                )

    def test_rejects_lesser_segment_longer_than_greater(self):
        with self.assertRaisesRegex(ValueError, "strictly longer"):
            proposition_i_3(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(0.0, 3.0),
                Point(3.0, 3.0),
            )

    def test_rejects_equal_or_tolerance_equal_segment_lengths(self):
        cases = (
            (Point(0.0, 2.0), Point(4.0, 2.0)),
            (Point(0.0, 2.0), Point(4.0 + 5e-10, 2.0)),
        )
        for c, d in cases:
            with self.subTest(c=c, d=d), self.assertRaisesRegex(
                ValueError, "strictly longer"
            ):
                proposition_i_3(
                    Point(0.0, 0.0),
                    Point(4.0, 0.0),
                    c,
                    d,
                )


class TestPropositionI4(unittest.TestCase):
    def assert_superposed(
        self,
        vertices: tuple[Point, Point, Point, Point, Point, Point],
    ) -> list[ProofStep]:
        """Check the seven proof steps and the resulting superposition."""
        a, b, c, d, e, f = vertices
        steps = proposition_i_4(*vertices)
        self.assertEqual(len(steps), 7)
        tri_abc = steps[0].elements[0]
        tri_def = steps[0].elements[1]
        d_aligned, e_aligned = steps[3].elements[:2]
        f_aligned = steps[4].elements[0]
        tri_aligned = steps[6].elements[1]

        assert isinstance(tri_abc, Triangle)
        assert isinstance(tri_def, Triangle)
        assert isinstance(d_aligned, Point)
        assert isinstance(e_aligned, Point)
        assert isinstance(f_aligned, Point)
        assert isinstance(tri_aligned, Triangle)
        self.assertTrue(tri_abc.is_congruent(tri_def))
        self.assertEqual(d_aligned, a)
        self.assertEqual(e_aligned, b)
        self.assertEqual(f_aligned, c)
        self.assertEqual(tri_aligned.vertices, (a, b, c))
        self.assertAlmostEqual(
            Segment(b, c).length,
            Segment(e_aligned, f_aligned).length,
        )
        self.assertAlmostEqual(tri_abc.area, tri_def.area)
        self.assertEqual(Angle(a, b, c), Angle(d, e, f))
        self.assertEqual(Angle(a, c, b), Angle(d, f, e))
        return steps

    def test_superposes_default_rotated_and_translated_sas_triangles(self):
        steps = self.assert_superposed(
            (
                Point(0.0, 0.0),
                Point(3.0, 0.0),
                Point(1.0, 2.0),
                Point(6.0, 0.0),
                Point(6.0, 3.0),
                Point(4.0, 1.0),
            )
        )

        self.assertIsInstance(steps[2].elements[0], Angle)
        self.assertIsInstance(steps[2].elements[1], Angle)
        self.assertIn(
            "Two straight lines cannot enclose a space",
            steps[5].justification,
        )

    def test_superposes_mirrored_sas_triangles(self):
        self.assert_superposed(
            (
                Point(0.0, 0.0),
                Point(3.0, 0.0),
                Point(1.0, 2.0),
                Point(6.0, 0.0),
                Point(6.0, 3.0),
                Point(8.0, 1.0),
            )
        )

    def test_rejects_degenerate_triangles(self):
        with self.assertRaises(ValueError):
            proposition_i_4(
                Point(0.0, 0.0),
                Point(3.0, 0.0),
                Point(1.0, 0.0),
                Point(6.0, 0.0),
                Point(6.0, 3.0),
                Point(4.0, 1.0),
            )

    def test_rejects_unequal_corresponding_sides(self):
        vertices = (
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
            Point(6.0, 0.0),
            Point(6.0, 4.0),
            Point(4.0, 1.0),
        )
        with self.assertRaisesRegex(ValueError, "SAS hypothesis"):
            proposition_i_4(*vertices)

        vertices = (
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
            Point(6.0, 0.0),
            Point(6.0, 3.0),
            Point(4.0, 2.0),
        )
        with self.assertRaisesRegex(ValueError, "SAS hypothesis"):
            proposition_i_4(*vertices)

    def test_rejects_unequal_included_angles(self):
        with self.assertRaisesRegex(ValueError, "SAS hypothesis"):
            proposition_i_4(
                Point(0.0, 0.0),
                Point(3.0, 0.0),
                Point(1.0, 2.0),
                Point(6.0, 0.0),
                Point(6.0, 3.0),
                Point(8.0, -1.0),
            )


class TestPropositionI5(unittest.TestCase):
    def assert_proves_isosceles_angles(
        self,
        a: Point,
        b: Point,
        c: Point,
        *,
        extension: float | None = None,
    ) -> list[ProofStep]:
        """Check construction points and equal sides, triangles, and angles."""
        steps = proposition_i_5(a, b, c, extension=extension)
        self.assertEqual(len(steps), 8)

        f, af, bf = steps[1].elements
        g, ag, cg = steps[2].elements
        fc, gb = steps[3].elements
        self.assertIsInstance(f, Point)
        self.assertIsInstance(g, Point)
        self.assertIsInstance(af, Segment)
        self.assertIsInstance(bf, Segment)
        self.assertIsInstance(ag, Segment)
        self.assertIsInstance(cg, Segment)
        self.assertIsInstance(fc, Segment)
        self.assertIsInstance(gb, Segment)

        self.assertAlmostEqual(af.length, ag.length)
        self.assertAlmostEqual(bf.length, cg.length)
        self.assertAlmostEqual(fc.length, gb.length)
        self.assertGreater(
            (f.x - b.x) * (b.x - a.x) + (f.y - b.y) * (b.y - a.y),
            0.0,
        )
        self.assertGreater(
            (g.x - c.x) * (c.x - a.x) + (g.y - c.y) * (c.y - a.y),
            0.0,
        )

        triangle_afc, triangle_agb = steps[4].elements[:2]
        triangle_bfc, triangle_cgb = steps[6].elements[:2]
        self.assertIsInstance(triangle_afc, Triangle)
        self.assertIsInstance(triangle_agb, Triangle)
        self.assertIsInstance(triangle_bfc, Triangle)
        self.assertIsInstance(triangle_cgb, Triangle)
        self.assertTrue(triangle_afc.is_congruent(triangle_agb))
        self.assertTrue(triangle_bfc.is_congruent(triangle_cgb))
        self.assertAlmostEqual(triangle_afc.area, triangle_agb.area)
        self.assertAlmostEqual(triangle_bfc.area, triangle_cgb.area)

        angle_fbc, angle_gcb = steps[6].elements[2:4]
        angle_bcf, angle_cbg = steps[6].elements[4:6]
        angle_abc, angle_acb = steps[7].elements
        self.assertEqual(angle_fbc, angle_gcb)
        self.assertEqual(angle_bcf, angle_cbg)
        self.assertEqual(angle_abc, angle_acb)
        return steps

    def test_constructs_isosceles_case_and_proves_equal_angles(self):
        steps = self.assert_proves_isosceles_angles(
            Point(0.0, 3.0),
            Point(-2.0, 0.0),
            Point(2.0, 0.0),
        )
        self.assertIn("Proposition I.3", steps[2].justification)
        self.assertEqual(steps[5].justification, "C.N. 3")
        self.assertEqual(steps[7].justification, "C.N. 3")

    def test_handles_rotated_translated_and_equilateral_triangles(self):
        self.assert_proves_isosceles_angles(
            Point(1.0, -1.0),
            Point(4.0, -3.0),
            Point(4.0, 1.0),
        )
        self.assert_proves_isosceles_angles(
            Point(0.0, math.sqrt(3.0)),
            Point(-1.0, 0.0),
            Point(1.0, 0.0),
        )

    def test_uses_a_custom_positive_extension(self):
        steps = self.assert_proves_isosceles_angles(
            Point(0.0, 3.0),
            Point(-2.0, 0.0),
            Point(2.0, 0.0),
            extension=1.25,
        )
        af = steps[1].elements[1]
        self.assertIsInstance(af, Segment)
        self.assertAlmostEqual(
            af.length,
            Segment(Point(0.0, 3.0), Point(-2.0, 0.0)).length + 1.25,
        )

    def test_rejects_degenerate_and_non_isosceles_triangles(self):
        with self.assertRaises(ValueError):
            proposition_i_5(
                Point(0.0, 0.0),
                Point(1.0, 0.0),
                Point(2.0, 0.0),
            )
        with self.assertRaisesRegex(ValueError, "AB and AC"):
            proposition_i_5(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(0.0, 1.0),
            )
        with self.assertRaisesRegex(ValueError, "AB and AC"):
            proposition_i_5(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(3.0, math.sqrt(3.0)),
            )

    def test_rejects_non_positive_or_non_finite_extension(self):
        vertices = (Point(0.0, 3.0), Point(-2.0, 0.0), Point(2.0, 0.0))
        for extension in (0.0, -1.0, math.inf, math.nan):
            with self.subTest(extension=extension):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    proposition_i_5(*vertices, extension=extension)


class TestPropositionI6(unittest.TestCase):
    def test_returns_the_requested_eight_step_reductio(self):
        steps = proposition_i_6(
            Point(0.0, 3.0),
            Point(-2.0, 0.0),
            Point(2.0, 0.0),
        )

        self.assertEqual(len(steps), 8)
        self.assertEqual([step.step_number for step in steps], list(range(1, 9)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(
            steps[1].justification,
            "Assumption (Reductio ad absurdum)",
        )
        self.assertEqual(steps[2].justification, "Proposition I.3 (hypothetical)")
        self.assertEqual(steps[3].justification, "Postulate 1")
        self.assertEqual(steps[4].justification, "Given / Assumption")
        self.assertEqual(
            steps[5].justification,
            "Proposition I.4 (hypothetical)",
        )
        self.assertEqual(steps[6].justification, "Common Notion 5")
        self.assertEqual(steps[7].justification, "Conclusion")

        d, db = steps[2].elements
        self.assertIsInstance(d, Point)
        self.assertIsInstance(db, Segment)
        self.assertAlmostEqual(db.length, 0.65 * Segment(
            Point(-2.0, 0.0),
            Point(0.0, 3.0),
        ).length)
        self.assertAlmostEqual(
            d.x,
            -2.0 + 0.65 * 2.0,
        )
        self.assertAlmostEqual(d.y, 0.65 * 3.0)
        self.assertIsInstance(steps[5].elements[0], Triangle)
        self.assertIsInstance(steps[5].elements[1], Triangle)
        self.assertEqual(
            steps[7].elements,
            (
                steps[0].elements[0],
                steps[1].elements[0],
                steps[1].elements[1],
            ),
        )

    def test_handles_rotated_and_equilateral_triangles(self):
        for a, b, c in (
            (
                Point(1.0, -1.0),
                Point(4.0, -3.0),
                Point(-2.0, -3.0),
            ),
            (
                Point(0.0, math.sqrt(3.0)),
                Point(-1.0, 0.0),
                Point(1.0, 0.0),
            ),
        ):
            with self.subTest(a=a, b=b, c=c):
                steps = proposition_i_6(a, b, c)
                self.assertEqual(len(steps), 8)
                self.assertEqual(steps[7].justification, "Conclusion")

    def test_rejects_unequal_base_angles(self):
        with self.assertRaisesRegex(ValueError, "Angles ABC and ACB"):
            proposition_i_6(
                Point(0.0, 3.0),
                Point(-2.0, 0.0),
                Point(1.0, 0.0),
            )


class TestPropositionI7(unittest.TestCase):
    def test_returns_the_requested_nine_step_contradiction(self):
        a = Point(0.0, 0.0)
        b = Point(4.0, 0.0)
        c = Point(1.5, 2.5)

        steps = proposition_i_7(a, b, c)

        self.assertEqual(len(steps), 9)
        self.assertEqual([step.step_number for step in steps], list(range(1, 10)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(
            steps[1].justification,
            "Assumption (Reductio ad absurdum)",
        )
        self.assertEqual(steps[2].justification, "Postulate 1")
        self.assertEqual(
            steps[3].justification,
            "Proposition I.5 (hypothetical)",
        )
        self.assertEqual(steps[4].justification, "Common Notion 5")
        self.assertEqual(steps[5].justification, "Common Notion 5")
        self.assertEqual(
            steps[6].justification,
            "Proposition I.5 (hypothetical)",
        )
        self.assertEqual(steps[7].justification, "Contradiction")
        self.assertEqual(steps[8].justification, "Conclusion")

        d, ad, bd = steps[1].elements
        self.assertIsInstance(d, Point)
        self.assertIsInstance(ad, Segment)
        self.assertIsInstance(bd, Segment)
        self.assertAlmostEqual(d.x, 2.72)
        self.assertAlmostEqual(d.y, 2.2)
        self.assertEqual(steps[2].elements, (Segment(c, d),))
        self.assertEqual(steps[8].elements, (Segment(a, b), Segment(a, c), Segment(b, c), c))

        tri_acd, ac, ad_again, angle_acd, angle_adc = steps[3].elements
        self.assertIsInstance(tri_acd, Triangle)
        self.assertIsInstance(ac, Segment)
        self.assertIsInstance(ad_again, Segment)
        self.assertIsInstance(angle_acd, Angle)
        self.assertIsInstance(angle_adc, Angle)
        self.assertGreater(angle_acd.measure, steps[4].elements[1].measure)
        self.assertGreater(
            steps[5].elements[0].measure,
            steps[5].elements[2].measure,
        )
        self.assertGreater(
            steps[5].elements[0].measure,
            angle_adc.measure,
        )

    def test_rejects_degenerate_triangle(self):
        with self.assertRaises(ValueError):
            proposition_i_7(
                Point(0.0, 0.0),
                Point(1.0, 0.0),
                Point(2.0, 0.0),
            )


class TestPropositionI8(unittest.TestCase):
    def test_returns_the_requested_eight_step_sss_proof(self):
        steps = proposition_i_8(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
            Point(6.0, 0.0),
            Point(9.0, 0.0),
            Point(7.0, 2.0),
        )

        self.assertEqual(len(steps), 8)
        self.assertEqual([step.step_number for step in steps], list(range(1, 9)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Given")
        self.assertEqual(
            steps[2].justification,
            "Superposition, Common Notion 4",
        )
        self.assertEqual(
            steps[3].justification,
            "Assumption (Reductio ad absurdum)",
        )
        self.assertEqual(steps[4].justification, "Proposition I.7")
        self.assertEqual(
            steps[5].justification,
            "Superposition, Common Notion 4",
        )
        self.assertEqual(steps[6].justification, "Common Notion 4")
        self.assertEqual(steps[7].justification, "Conclusion")

        e_aligned, f_aligned, ef_aligned = steps[2].elements
        self.assertIsInstance(e_aligned, Point)
        self.assertIsInstance(f_aligned, Point)
        self.assertIsInstance(ef_aligned, Segment)
        self.assertAlmostEqual(e_aligned.x, 3.0)
        self.assertAlmostEqual(f_aligned.x, 1.0)
        self.assertEqual(
            steps[5].elements,
            (
                steps[5].elements[0],
                steps[5].elements[1],
                steps[5].elements[2],
            ),
        )
        self.assertTrue(steps[7].elements[0].is_congruent(
            steps[7].elements[1]
        ))

    def test_rejects_non_sss_triangles(self):
        with self.assertRaisesRegex(ValueError, "SSS hypothesis"):
            proposition_i_8(
                Point(0.0, 0.0),
                Point(3.0, 0.0),
                Point(1.0, 2.0),
                Point(6.0, 0.0),
                Point(9.0, 0.0),
                Point(7.0, 1.0),
            )


class TestPropositionI9(unittest.TestCase):
    def test_bisects_the_given_angle(self):
        steps = proposition_i_9(
            Point(0.0, 0.0),
            Point(3.0, 0.0),
            Point(1.0, 2.0),
        )

        self.assertEqual(len(steps), 9)
        self.assertEqual([step.step_number for step in steps], list(range(1, 10)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Construction")
        self.assertEqual(steps[2].justification, "Proposition I.3")
        self.assertEqual(steps[3].justification, "Postulate 1")
        self.assertEqual(steps[4].justification, "Proposition I.1")
        self.assertEqual(steps[5].justification, "Postulate 1")
        self.assertEqual(
            steps[6].justification,
            "Proposition I.3, Definition 20",
        )
        self.assertEqual(steps[7].justification, "Proposition I.8")
        self.assertEqual(steps[8].justification, "Conclusion")

        d, ad = steps[1].elements
        e, ae = steps[2].elements
        self.assertIsInstance(d, Point)
        self.assertIsInstance(e, Point)
        self.assertIsInstance(ad, Segment)
        self.assertIsInstance(ae, Segment)
        self.assertAlmostEqual(ad.length, ae.length)
        self.assertLess(ad.length, Segment(Point(0.0, 0.0), Point(3.0, 0.0)).length)
        self.assertLess(ad.length, Segment(Point(0.0, 0.0), Point(1.0, 2.0)).length)

        f, tri_def = steps[4].elements
        self.assertIsInstance(f, Point)
        self.assertIsInstance(tri_def, Triangle)
        cross_de_a = (
            (e.x - d.x) * (0.0 - d.y)
            - (e.y - d.y) * (0.0 - d.x)
        )
        cross_de_f = (
            (e.x - d.x) * (f.y - d.y)
            - (e.y - d.y) * (f.x - d.x)
        )
        self.assertLess(cross_de_a * cross_de_f, 0.0)

        angle_daf, angle_eaf = steps[7].elements[2:]
        self.assertIsInstance(angle_daf, Angle)
        self.assertIsInstance(angle_eaf, Angle)
        self.assertEqual(angle_daf, angle_eaf)

    def test_handles_a_sixty_degree_and_obtuse_angle(self):
        for angle_points in (
            (
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(1.0, math.sqrt(3.0)),
            ),
            (
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(-1.0, 1.0),
            ),
        ):
            with self.subTest(angle_points=angle_points):
                steps = proposition_i_9(*angle_points)
                self.assertEqual(len(steps), 9)
                angle_daf, angle_eaf = steps[7].elements[2:]
                self.assertEqual(angle_daf, angle_eaf)

    def test_rejects_degenerate_angle(self):
        with self.assertRaises(ValueError):
            proposition_i_9(
                Point(0.0, 0.0),
                Point(1.0, 0.0),
                Point(2.0, 0.0),
            )


class TestPropositionI10(unittest.TestCase):
    def test_bisects_a_finite_segment(self):
        steps = proposition_i_10(
            Point(0.0, 0.0),
            Point(4.0, 0.0),
        )

        self.assertEqual(len(steps), 6)
        self.assertEqual([step.step_number for step in steps], list(range(1, 7)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Proposition I.1")
        self.assertEqual(steps[2].justification, "Proposition I.9")
        self.assertEqual(
            steps[3].justification,
            "Definition 20, Proposition I.9",
        )
        self.assertEqual(steps[4].justification, "Proposition I.4")
        self.assertEqual(steps[5].justification, "Conclusion")

        d, ad, bd = steps[5].elements
        self.assertIsInstance(d, Point)
        self.assertIsInstance(ad, Segment)
        self.assertIsInstance(bd, Segment)
        self.assertAlmostEqual(d.x, 2.0)
        self.assertAlmostEqual(d.y, 0.0)
        self.assertAlmostEqual(ad.length, bd.length)
        self.assertAlmostEqual(ad.length, 2.0)

        tri_acd, tri_bcd, ac, bc, cd, angle_acd, angle_bcd = steps[3].elements
        self.assertIsInstance(tri_acd, Triangle)
        self.assertIsInstance(tri_bcd, Triangle)
        self.assertIsInstance(ac, Segment)
        self.assertIsInstance(bc, Segment)
        self.assertIsInstance(cd, Segment)
        self.assertIsInstance(angle_acd, Angle)
        self.assertIsInstance(angle_bcd, Angle)
        self.assertEqual(angle_acd, angle_bcd)

    def test_supports_the_other_equilateral_intersection(self):
        steps = proposition_i_10(
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            choose_second=True,
        )

        d = steps[5].elements[0]
        self.assertIsInstance(d, Point)
        self.assertAlmostEqual(d.x, 2.0)
        self.assertAlmostEqual(d.y, 0.0)

    def test_rejects_a_zero_length_segment(self):
        point = Point(1.0, 2.0)

        with self.assertRaises(ValueError):
            proposition_i_10(point, point)


class TestPropositionI11(unittest.TestCase):
    def test_draws_a_perpendicular_at_a_point_on_the_line(self):
        steps = proposition_i_11(
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            Point(2.0, 0.0),
        )

        self.assertEqual(len(steps), 9)
        self.assertEqual([step.step_number for step in steps], list(range(1, 10)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Construction")
        self.assertEqual(steps[2].justification, "Proposition I.3")
        self.assertEqual(steps[3].justification, "Proposition I.1")
        self.assertEqual(steps[4].justification, "Postulate 1")
        self.assertEqual(
            steps[5].justification,
            "Proposition I.3, Definition 20",
        )
        self.assertEqual(steps[7].justification, "Definition 10")
        self.assertEqual(steps[8].justification, "Conclusion")

        d, cd = steps[1].elements
        e, ce = steps[2].elements
        self.assertIsInstance(d, Point)
        self.assertIsInstance(e, Point)
        self.assertAlmostEqual(cd.length, ce.length)
        self.assertAlmostEqual(d.x, 1.0)
        self.assertAlmostEqual(e.x, 3.0)

        angle_dcf, angle_ecf = steps[7].elements[2:]
        self.assertIsInstance(angle_dcf, Angle)
        self.assertIsInstance(angle_ecf, Angle)
        self.assertEqual(angle_dcf, angle_ecf)
        self.assertTrue(angle_dcf.is_right_angle)
        self.assertTrue(angle_ecf.is_right_angle)

    def test_supports_the_other_perpendicular_side(self):
        steps = proposition_i_11(
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            Point(2.0, 0.0),
            choose_second=True,
        )

        f = steps[3].elements[0]
        self.assertIsInstance(f, Point)
        self.assertLess(f.y, 0.0)

    def test_rejects_a_point_not_strictly_on_the_line(self):
        for point in (
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            Point(2.0, 1.0),
        ):
            with self.subTest(point=point):
                with self.assertRaises(ValueError):
                    proposition_i_11(
                        Point(0.0, 0.0),
                        Point(4.0, 0.0),
                        point,
                    )


class TestPropositionI12(unittest.TestCase):
    def test_draws_a_perpendicular_to_a_line_from_a_point(self):
        steps = proposition_i_12(
            Point(0.0, 0.0),
            Point(4.0, 0.0),
            Point(2.0, 2.0),
        )

        self.assertEqual(len(steps), 10)
        self.assertEqual([step.step_number for step in steps], list(range(1, 11)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Construction")
        self.assertEqual(steps[2].justification, "Postulate 3")
        self.assertEqual(
            steps[3].justification,
            "Line-circle intersection (implicit in Euclid)",
        )
        self.assertEqual(steps[4].justification, "Proposition I.10")
        self.assertEqual(steps[5].justification, "Postulate 1")
        self.assertEqual(
            steps[6].justification,
            "Proposition I.10, Definition 15",
        )
        self.assertEqual(steps[7].justification, "Proposition I.8")
        self.assertEqual(steps[8].justification, "Definition 10")
        self.assertEqual(steps[9].justification, "Conclusion")

        e, g, eg = steps[3].elements
        h, eh, gh = steps[4].elements
        self.assertIsInstance(e, Point)
        self.assertIsInstance(g, Point)
        self.assertIsInstance(h, Point)
        self.assertIsInstance(eg, Segment)
        self.assertAlmostEqual(eh.length, gh.length)
        self.assertAlmostEqual(h.x, 2.0)
        self.assertAlmostEqual(h.y, 0.0)

        angle_che, angle_chg = steps[7].elements[2:]
        self.assertIsInstance(angle_che, Angle)
        self.assertIsInstance(angle_chg, Angle)
        self.assertEqual(angle_che, angle_chg)
        self.assertTrue(angle_che.is_right_angle)
        self.assertTrue(angle_chg.is_right_angle)

    def test_rejects_a_point_on_the_line(self):
        with self.assertRaisesRegex(ValueError, "must not lie"):
            proposition_i_12(
                Point(0.0, 0.0),
                Point(4.0, 0.0),
                Point(2.0, 0.0),
            )


class TestPropositionI13(unittest.TestCase):
    def test_oblique_line_makes_angles_equal_to_two_right_angles(self):
        steps = proposition_i_13(
        Point(1.0, 2.0),
        Point(2.0, 0.0),
        Point(0.0, 0.0),
        Point(4.0, 0.0),
        )

        self.assertEqual(len(steps), 7)
        self.assertEqual([step.step_number for step in steps], list(range(1, 8)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(steps[1].justification, "Proposition I.11")
        self.assertEqual(steps[2].justification, "Definition 10")
        self.assertEqual(steps[3].justification, "Common Notion 2")
        self.assertEqual(steps[4].justification, "Common Notion 2")
        self.assertEqual(steps[5].justification, "Common Notion 1")
        self.assertEqual(steps[6].justification, "Conclusion")

        e, be = steps[1].elements
        self.assertIsInstance(e, Point)
        self.assertIsInstance(be, Segment)
        cross_cd_a = (
        (4.0 - 0.0) * (2.0 - 0.0)
        - (0.0 - 0.0) * (1.0 - 0.0)
        )
        cross_cd_e = (
        (4.0 - 0.0) * (e.y - 0.0)
        - (0.0 - 0.0) * (e.x - 0.0)
        )
        self.assertGreater(cross_cd_a * cross_cd_e, 0.0)

        angle_cbe, angle_ebd = steps[2].elements[2:]
        self.assertIsInstance(angle_cbe, Angle)
        self.assertIsInstance(angle_ebd, Angle)
        self.assertTrue(angle_cbe.is_right_angle)
        self.assertTrue(angle_ebd.is_right_angle)

    def test_right_angle_returns_a_short_two_step_proof(self):
        steps = proposition_i_13(
            Point(2.0, 2.0),
            Point(2.0, 0.0),
            Point(0.0, 0.0),
            Point(4.0, 0.0),
        )

        self.assertEqual(len(steps), 2)
        self.assertEqual(steps[1].justification, "Definition 10")

    def test_handles_a_large_cba_angle_by_swapping_c_and_d(self):
        steps = proposition_i_13(
            Point(4.0, 2.0),
            Point(2.0, 0.0),
            Point(0.0, 0.0),
            Point(4.0, 0.0),
        )

        self.assertEqual(len(steps), 7)
        e = steps[1].elements[0]
        self.assertIsInstance(e, Point)
        self.assertGreater(e.y, 0.0)

    def test_rejects_invalid_line_and_point_placement(self):
        with self.assertRaisesRegex(ValueError, "strictly between"):
            proposition_i_13(
                Point(1.0, 2.0),
                Point(0.0, 0.0),
                Point(0.0, 0.0),
                Point(4.0, 0.0),
            )
        with self.assertRaisesRegex(ValueError, "not lie"):
            proposition_i_13(
                Point(1.0, 0.0),
                Point(2.0, 0.0),
                Point(0.0, 0.0),
                Point(4.0, 0.0),
            )


class TestPropositionI14(unittest.TestCase):
    def test_returns_the_requested_contradiction_steps(self):
        steps = proposition_i_14(
            Point(0.0, 0.0),
            Point(2.0, 0.0),
            Point(2.0, 3.0),
            Point(2.0, -3.0),
        )

        self.assertEqual(len(steps), 7)
        self.assertEqual([step.step_number for step in steps], list(range(1, 8)))
        self.assertEqual(steps[0].justification, "Given")
        self.assertEqual(
            steps[1].justification,
            "Assumption (Reductio ad absurdum)",
        )
        self.assertEqual(steps[2].justification, "Proposition I.13 (hypothetical)")
        self.assertEqual(steps[3].justification, "Postulate 4, Common Notion 1")
        self.assertEqual(steps[4].justification, "Common Notion 3")
        self.assertEqual(steps[5].justification, "Common Notion 5")
        self.assertEqual(steps[6].justification, "Conclusion")

        e, be = steps[1].elements
        self.assertIsInstance(e, Point)
        self.assertIsInstance(be, Segment)
        self.assertGreater(e.y, -3.0)
        self.assertLess(e.y, 0.0)

        angle_abe, angle_abd = steps[4].elements
        self.assertIsInstance(angle_abe, Angle)
        self.assertIsInstance(angle_abd, Angle)
        self.assertLess(angle_abe.measure, angle_abd.measure)
        self.assertIsInstance(steps[6].elements[3], Segment)

    def test_rejects_invalid_ray_and_angle_hypotheses(self):
        with self.assertRaisesRegex(ValueError, "distinct"):
            proposition_i_14(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(2.0, 0.0),
                Point(2.0, -3.0),
            )
        with self.assertRaisesRegex(ValueError, "opposite sides"):
            proposition_i_14(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(2.0, 3.0),
                Point(3.0, 2.0),
            )
        with self.assertRaisesRegex(ValueError, "two right angles"):
            proposition_i_14(
                Point(0.0, 0.0),
                Point(2.0, 0.0),
                Point(2.0, 3.0),
                Point(3.0, -1.0),
            )

if __name__ == "__main__":
    unittest.main()
