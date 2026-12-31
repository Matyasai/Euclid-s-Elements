import math
from dataclasses import dataclass

from math_framework.geometry import (
    Angle,
    Circle,
    Line,
    Point,
    Segment,
    Triangle,
)
from math_framework.intersections import intersect_circles, intersect_line_circle
from math_framework.tolerance import is_close

from .postulates import postulate_1, postulate_2, postulate_3


@dataclass(frozen=True)
class ProofStep:
    """Represent a single step in a geometric proof animation."""

    step_number: int
    description: str
    justification: str
    elements: tuple[
        Point | Segment | Circle | Line | Triangle | Angle, ...
    ]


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


def proposition_i_3(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
    *,
    choose_second: bool = False,
) -> list[ProofStep]:
    """Cut a segment equal to CD from the greater segment AB at A.

    The construction rejects equal or reversed lengths and reuses Proposition
    I.2 to place the lesser segment before intersecting it with AB.
    """
    ab = postulate_1(a, b)
    cd = postulate_1(c, d)
    if ab.length < cd.length or is_close(ab.length, cd.length):
        raise ValueError("Segment AB must be strictly longer than segment CD.")

    seg_start, seg_end = (d, c) if a == c else (c, d)
    i2_steps = proposition_i_2(
        a,
        seg_start,
        seg_end,
        choose_second=choose_second,
    )
    al = i2_steps[-1].elements[0]
    assert isinstance(al, Segment)
    circle_a = postulate_3(a, al.length)
    line_ab = postulate_2(ab)
    intersections = intersect_line_circle(line_ab, circle_a)
    e = max(
        intersections,
        key=lambda point: (
            (point.x - a.x) * (b.x - a.x)
            + (point.y - a.y) * (b.y - a.y)
        ),
    )
    ae = postulate_1(a, e)

    return [
        ProofStep(
            1,
            "Given greater segment AB and lesser segment CD.",
            "Given",
            (ab, cd),
        ),
        ProofStep(
            2,
            "Place segment AL equal to CD at point A.",
            "Proposition I.2",
            (a, al),
        ),
        ProofStep(
            3,
            "Draw a circle centered at A with radius AL.",
            "Postulate 3",
            (circle_a,),
        ),
        ProofStep(
            4,
            "Mark intersection point E where the circle cuts segment AB.",
            "Line-circle intersection (implicit in Euclid)",
            (e,),
        ),
        ProofStep(
            5,
            "Draw cut-off segment AE. Since AE = AL (radii of circle A) "
            "and AL = CD (Proposition I.2), AE = CD.",
            "Def. 15, C.N. 1",
            (ae,),
        ),
    ]


def _superpose_triangle(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
    e: Point,
    f: Point,
    ab_length: float,
    de_length: float,
) -> tuple[Point, Point, Point]:
    """Map DEF onto ABC, reflecting across AB when orientations differ."""
    ux = (b.x - a.x) / ab_length
    uy = (b.y - a.y) / ab_length
    nx, ny = -uy, ux
    px = (e.x - d.x) / de_length
    py = (e.y - d.y) / de_length
    qx, qy = -py, px
    c_side = (c.x - a.x) * nx + (c.y - a.y) * ny
    f_side = (f.x - d.x) * qx + (f.y - d.y) * qy
    sign = -1.0 if c_side * f_side < 0.0 else 1.0

    def align(point: Point) -> Point:
        """Transform a source point into the corresponding target frame."""
        dx, dy = point.x - d.x, point.y - d.y
        along = dx * px + dy * py
        perpendicular = dx * qx + dy * qy
        return Point(
            a.x + along * ux + sign * perpendicular * nx,
            a.y + along * uy + sign * perpendicular * ny,
        )

    return align(d), align(e), align(f)


def proposition_i_4(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
    e: Point,
    f: Point,
) -> list[ProofStep]:
    """Prove triangle congruence from two sides and their included angle."""
    tri_abc = Triangle(a, b, c)
    tri_def = Triangle(d, e, f)
    ab = Segment(a, b)
    ac = Segment(a, c)
    bc = Segment(b, c)
    de = Segment(d, e)
    df = Segment(d, f)
    ef = Segment(e, f)
    angle_a = Angle(b, a, c)
    angle_d = Angle(e, d, f)

    if not (
        is_close(ab.length, de.length)
        and is_close(ac.length, df.length)
        and angle_a == angle_d
    ):
        raise ValueError(
            "Triangles do not satisfy the SAS hypothesis "
            "(AB = DE, AC = DF, angle BAC = angle EDF)."
        )

    d_aligned, e_aligned, f_aligned = _superpose_triangle(
        a,
        b,
        c,
        d,
        e,
        f,
        ab.length,
        de.length,
    )
    tri_aligned = Triangle(d_aligned, e_aligned, f_aligned)
    aligned_de = Segment(d_aligned, e_aligned)
    aligned_df = Segment(d_aligned, f_aligned)
    aligned_ef = Segment(e_aligned, f_aligned)

    return [
        ProofStep(1, "Given triangles ABC and DEF.", "Given", (tri_abc, tri_def)),
        ProofStep(
            2,
            "Corresponding sides AB = DE and AC = DF.",
            "Given",
            (ab, de, ac, df),
        ),
        ProofStep(
            3,
            "Included angles BAC and EDF are equal.",
            "Given",
            (angle_a, angle_d),
        ),
        ProofStep(
            4,
            "Superpose D onto A and align DE along AB; since DE = AB, "
            "E coincides with B.",
            "Superposition, C.N. 4",
            (d_aligned, e_aligned, aligned_de),
        ),
        ProofStep(
            5,
            "Since ∠EDF = ∠BAC and DF = AC, ray DF falls along AC and "
            "F coincides with C.",
            "Superposition, C.N. 4",
            (f_aligned, aligned_df),
        ),
        ProofStep(
            6,
            "Since E coincides with B and F coincides with C, base EF "
            "coincides with BC.",
            "Two straight lines cannot enclose a space, C.N. 4",
            (aligned_ef,),
        ),
        ProofStep(
            7,
            "Triangle DEF coincides completely with ABC, so BC = EF, "
            "angle ABC equals angle DEF, angle ACB equals angle DFE, "
            "and the areas are equal.",
            "C.N. 4",
            (tri_abc, tri_aligned, bc, ef),
        ),
    ]


def proposition_i_5(
    a: Point,
    b: Point,
    c: Point,
    *,
    extension: float | None = None,
) -> list[ProofStep]:
    """Build the produced legs and return eight ordered proof steps.

    The triangle must be nondegenerate with AB = AC, and the extension must be
    finite and positive.
    """
    triangle_abc = Triangle(a, b, c)
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    if not is_close(ab.length, ac.length):
        raise ValueError("Segments AB and AC must be equal.")

    extension_length = ab.length * 0.5 if extension is None else extension
    if not math.isfinite(extension_length) or extension_length <= 0.0:
        raise ValueError("The extension length must be finite and positive.")

    line_ab = postulate_2(ab)
    circle_b = postulate_3(b, extension_length)
    points_on_ab = intersect_line_circle(line_ab, circle_b)
    f = max(
        points_on_ab,
        key=lambda point: (point.x - b.x) * (b.x - a.x)
        + (point.y - b.y) * (b.y - a.y),
    )
    af = postulate_1(a, f)
    bf = postulate_1(b, f)

    line_ac = postulate_2(ac)
    circle_c = postulate_3(c, af.length)
    points_on_ac = intersect_line_circle(line_ac, circle_c)
    helper_point = max(
        points_on_ac,
        key=lambda point: (point.x - c.x) * (c.x - a.x)
        + (point.y - c.y) * (c.y - a.y),
    )
    i3_steps = proposition_i_3(a, helper_point, a, f)
    g_element = i3_steps[3].elements[0]
    assert isinstance(g_element, Point)
    g = g_element
    ag = postulate_1(a, g)
    cg = postulate_1(c, g)

    fc = postulate_1(f, c)
    gb = postulate_1(g, b)
    triangle_afc = Triangle(a, f, c)
    triangle_agb = Triangle(a, g, b)
    proposition_i_4(a, f, c, a, g, b)

    triangle_bfc = Triangle(b, f, c)
    triangle_cgb = Triangle(c, g, b)
    proposition_i_4(f, b, c, g, c, b)
    angle_fbc = Angle(f, b, c)
    angle_gcb = Angle(g, c, b)
    angle_bcf = Angle(b, c, f)
    angle_cbg = Angle(c, b, g)
    angle_abc = Angle(a, b, c)
    angle_acb = Angle(a, c, b)

    return [
        ProofStep(
            1,
            "Given isosceles triangle ABC with AB = AC.",
            "Given",
            (triangle_abc, ab, ac),
        ),
        ProofStep(
            2,
            "Produce AB past B to F.",
            "Postulate 2",
            (f, af, bf),
        ),
        ProofStep(
            3,
            "Produce AC past C to G so that AG = AF.",
            "Postulate 2, Proposition I.3",
            (g, ag, cg),
        ),
        ProofStep(
            4,
            "Join FC and GB.",
            "Postulate 1",
            (fc, gb),
        ),
        ProofStep(
            5,
            "Triangles AFC and AGB are equal by SAS, so FC = GB and "
            "angles AFC = AGB and ACF = ABG.",
            "Proposition I.4",
            (
                triangle_afc,
                triangle_agb,
                fc,
                gb,
                Angle(a, f, c),
                Angle(a, g, b),
                Angle(a, c, f),
                Angle(a, b, g),
            ),
        ),
        ProofStep(
            6,
            "Since AF = AG and AB = AC, the remainders BF and CG are equal.",
            "C.N. 3",
            (bf, cg),
        ),
        ProofStep(
            7,
            "Triangles BFC and CGB are equal by SAS, so angles FBC = GCB "
            "and BCF = CBG.",
            "Proposition I.4",
            (
                triangle_bfc,
                triangle_cgb,
                angle_fbc,
                angle_gcb,
                angle_bcf,
                angle_cbg,
            ),
        ),
        ProofStep(
            8,
            "Subtracting equal angles from equal angles gives equal base "
            "angles ABC and ACB.",
            "C.N. 3",
            (angle_abc, angle_acb),
        ),
    ]


def proposition_i_6(a: Point, b: Point, c: Point) -> list[ProofStep]:
    """Show by reductio that equal base angles imply equal opposite sides."""
    triangle_abc = Triangle(a, b, c)
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    bc = postulate_1(b, c)
    angle_b = Angle(a, b, c)
    angle_c = Angle(a, c, b)
    if not angle_b == angle_c:
        raise ValueError("Angles ABC and ACB must be equal.")

    d = Point(
        b.x + 0.65 * (a.x - b.x),
        b.y + 0.65 * (a.y - b.y),
    )
    db = postulate_1(d, b)
    dc = postulate_1(d, c)
    triangle_dbc = Triangle(d, b, c)
    angle_dbc = Angle(d, b, c)
    return [
        ProofStep(
            1,
            "Given triangle ABC with angle ABC equal to angle ACB.",
            "Given",
            (triangle_abc, angle_b, angle_c),
        ),
        ProofStep(
            2,
            "Assume for contradiction that AB != AC; without loss of "
            "generality, suppose AB > AC (the case AC > AB is symmetric).",
            "Assumption (Reductio ad absurdum)",
            (ab, ac),
        ),
        ProofStep(
            3,
            "Mark hypothetical point D on BA such that supposedly DB = AC.",
            "Proposition I.3 (hypothetical)",
            (d, db),
        ),
        ProofStep(
            4,
            "Draw segment DC.",
            "Postulate 1",
            (dc,),
        ),
        ProofStep(
            5,
            "Compare the supposed SAS parts: DB = AC (assumed), BC is "
            "common, and included angles angle DBC = angle ACB (given).",
            "Given / Assumption",
            (db, ac, bc, angle_dbc, angle_c),
        ),
        ProofStep(
            6,
            "Under this assumption, triangle DBC equals triangle ACB in "
            "area (and DC = AB).",
            "Proposition I.4 (hypothetical)",
            (triangle_dbc, triangle_abc),
        ),
        ProofStep(
            7,
            "Contradiction: triangle DBC lies strictly inside triangle ACB, "
            "so the part cannot equal the whole.",
            "Common Notion 5",
            (triangle_dbc, triangle_abc),
        ),
        ProofStep(
            8,
            "Reject the assumption; therefore AB = AC.",
            "Conclusion",
            (triangle_abc, ab, ac),
        ),
    ]


def proposition_i_7(a: Point, b: Point, c: Point) -> list[ProofStep]:
    """Show schematically that two circles meet on only one side of their centers."""
    triangle_abc = Triangle(a, b, c)
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    bc = postulate_1(b, c)

    d = Point(
        c.x + 0.35 * (b.x - a.x) - 0.12 * (c.x - a.x),
        c.y + 0.35 * (b.y - a.y) - 0.12 * (c.y - a.y),
    )
    ad = postulate_1(a, d)
    bd = postulate_1(b, d)
    cd = postulate_1(c, d)
    triangle_acd = Triangle(a, c, d)
    triangle_bcd = Triangle(b, c, d)
    angle_acd = Angle(a, c, d)
    angle_adc = Angle(a, d, c)
    angle_dcb = Angle(d, c, b)
    angle_cdb = Angle(c, d, b)

    return [
        ProofStep(
            1,
            "Given segment AB and point C with segments AC and BC forming "
            "triangle ABC.",
            "Given",
            (ab, ac, bc, c),
        ),
        ProofStep(
            2,
            "Assume for contradiction that a distinct point D exists on the "
            "same side of AB such that AD = AC and BD = BC (the case where D "
            "lies inside triangle ABC follows analogously using the angles "
            "under the base from Proposition I.5).",
            "Assumption (Reductio ad absurdum)",
            (d, ad, bd),
        ),
        ProofStep(
            3,
            "Draw segment CD.",
            "Postulate 1",
            (cd,),
        ),
        ProofStep(
            4,
            "Under the assumption AC = AD, triangle ACD is isosceles, so "
            "base angles angle ACD and angle ADC are equal.",
            "Proposition I.5 (hypothetical)",
            (triangle_acd, ac, ad, angle_acd, angle_adc),
        ),
        ProofStep(
            5,
            "Since ray CB lies between CA and CD, angle ACD contains "
            "angle DCB, so angle ACD is greater than angle DCB.",
            "Common Notion 5",
            (angle_acd, angle_dcb),
        ),
        ProofStep(
            6,
            "Since ray DA lies between DC and DB, angle CDB contains "
            "angle ADC, so angle CDB is greater than angle ADC; combining "
            "this with angle ADC = angle ACD > angle DCB gives "
            "angle CDB > angle DCB.",
            "Common Notion 5",
            (angle_cdb, angle_adc, angle_dcb),
        ),
        ProofStep(
            7,
            "Under the assumption BC = BD, triangle BCD is isosceles, so "
            "base angles angle CDB and angle DCB are equal.",
            "Proposition I.5 (hypothetical)",
            (triangle_bcd, bc, bd, angle_cdb, angle_dcb),
        ),
        ProofStep(
            8,
            "Contradiction: angle CDB cannot be both strictly greater than "
            "and equal to angle DCB.",
            "Contradiction",
            (angle_cdb, angle_dcb),
        ),
        ProofStep(
            9,
            "Reject the assumption; no distinct point D on the same side of "
            "AB can satisfy AD = AC and BD = BC.",
            "Conclusion",
            (ab, ac, bc, c),
        ),
    ]


def proposition_i_8(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
    e: Point,
    f: Point,
) -> list[ProofStep]:
    """Prove triangle congruence from three corresponding equal sides."""
    tri_abc = Triangle(a, b, c)
    tri_def = Triangle(d, e, f)
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    bc = postulate_1(b, c)
    de = postulate_1(d, e)
    df = postulate_1(d, f)
    ef = postulate_1(e, f)
    if not (
        is_close(ab.length, de.length)
        and is_close(ac.length, df.length)
        and is_close(bc.length, ef.length)
    ):
        raise ValueError("Triangles do not satisfy the SSS hypothesis.")

    d_aligned, e_aligned, f_aligned = _superpose_triangle(
        b,
        c,
        a,
        e,
        f,
        d,
        bc.length,
        ef.length,
    )
    tri_aligned = Triangle(d_aligned, e_aligned, f_aligned)
    ef_aligned = postulate_1(e_aligned, f_aligned)
    de_aligned = postulate_1(d_aligned, e_aligned)
    df_aligned = postulate_1(d_aligned, f_aligned)

    g = Point(
        a.x + 0.08 * (c.x - b.x),
        a.y + 0.08 * (c.y - b.y),
    )
    bg = postulate_1(b, g)
    cg = postulate_1(c, g)

    angle_a = Angle(b, a, c)
    angle_d = Angle(e, d, f)
    angle_b = Angle(a, b, c)
    angle_e = Angle(d, e, f)
    angle_c = Angle(a, c, b)
    angle_f = Angle(d, f, e)

    return [
        ProofStep(
            1,
            "Given triangles ABC and DEF with equal corresponding sides "
            "AB = DE, AC = DF, and BC = EF.",
            "Given",
            (tri_abc, tri_def),
        ),
        ProofStep(
            2,
            "Highlight the three equal side pairs: AB = DE, AC = DF, and "
            "base BC = EF.",
            "Given",
            (ab, de, ac, df, bc, ef),
        ),
        ProofStep(
            3,
            "Superpose E onto B and align base EF along BC (flipping across "
            "BC if oppositely oriented); since EF = BC, F coincides with C.",
            "Superposition, Common Notion 4",
            (d_aligned, e_aligned, ef_aligned),
        ),
        ProofStep(
            4,
            "Assume for contradiction that vertex D does not fall on A, "
            "landing instead at a distinct point G on the same side of BC "
            "with BG = BA and CG = CA.",
            "Assumption (Reductio ad absurdum)",
            (g, bg, cg),
        ),
        ProofStep(
            5,
            "Contradiction: two distinct points A and G cannot lie on the "
            "same side of BC with BG = BA and CG = CA.",
            "Proposition I.7",
            (a, g, ab, ac, bg, cg, bc),
        ),
        ProofStep(
            6,
            "Reject the assumption: D coincides with A, so sides DE and DF "
            "coincide with AB and AC respectively.",
            "Superposition, Common Notion 4",
            (d_aligned, de_aligned, df_aligned),
        ),
        ProofStep(
            7,
            "Since the equal sides coincide, the angles contained by them "
            "coincide as well: angle BAC = angle EDF (and similarly "
            "angle ABC = angle DEF, angle ACB = angle DFE).",
            "Common Notion 4",
            (angle_a, angle_d, angle_b, angle_e, angle_c, angle_f),
        ),
        ProofStep(
            8,
            "Triangle DEF coincides completely with triangle ABC; therefore "
            "the two triangles are congruent.",
            "Conclusion",
            (tri_abc, tri_aligned),
        ),
    ]


def proposition_i_9(a: Point, b: Point, c: Point) -> list[ProofStep]:
    """Construct the bisector of a given angle using I.1, I.3, and I.8."""
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    angle_bac = Angle(b, a, c)
    distance = 0.5 * min(ab.length, ac.length)
    ab_unit = (
        (b.x - a.x) / ab.length,
        (b.y - a.y) / ab.length,
    )
    d = Point(
        a.x + distance * ab_unit[0],
        a.y + distance * ab_unit[1],
    )
    ad = postulate_1(a, d)

    i3_steps = proposition_i_3(a, c, a, d)
    e_element = i3_steps[3].elements[0]
    assert isinstance(e_element, Point)
    e = e_element
    ae = postulate_1(a, e)
    de = postulate_1(d, e)

    i1_steps = proposition_i_1(d, e)
    i1_other_steps = proposition_i_1(d, e, choose_second=True)
    f_candidates = (
        i1_steps[3].elements[0],
        i1_other_steps[3].elements[0],
    )
    assert all(isinstance(point, Point) for point in f_candidates)
    cross_de_a = (e.x - d.x) * (a.y - d.y) - (
        e.y - d.y
    ) * (a.x - d.x)
    f = next(
        point
        for point in f_candidates
        if isinstance(point, Point)
        if ((e.x - d.x) * (point.y - d.y) - (e.y - d.y) * (
            point.x - d.x
        ))
        * cross_de_a
        < 0.0
    )
    tri_def = Triangle(d, e, f)
    af = postulate_1(a, f)
    df = postulate_1(d, f)
    ef = postulate_1(e, f)
    tri_adf = Triangle(a, d, f)
    tri_aef = Triangle(a, e, f)
    angle_daf = Angle(d, a, f)
    angle_eaf = Angle(e, a, f)

    proposition_i_8(a, d, f, a, e, f)

    return [
        ProofStep(
            1,
            "Given angle BAC with vertex A and sides AB and AC.",
            "Given",
            (angle_bac, ab, ac),
        ),
        ProofStep(
            2,
            "Choose a point D on segment AB, giving segment AD.",
            "Construction",
            (d, ad),
        ),
        ProofStep(
            3,
            "Cut off segment AE from AC equal to AD.",
            "Proposition I.3",
            (e, ae),
        ),
        ProofStep(
            4,
            "Draw segment DE.",
            "Postulate 1",
            (de,),
        ),
        ProofStep(
            5,
            "Construct equilateral triangle DEF on segment DE, on the side "
            "opposite vertex A.",
            "Proposition I.1",
            (f, tri_def),
        ),
        ProofStep(
            6,
            "Draw segment AF.",
            "Postulate 1",
            (af,),
        ),
        ProofStep(
            7,
            "Compare the corresponding sides of triangles ADF and AEF: "
            "AD = AE, AF is common, and DF = EF.",
            "Proposition I.3, Definition 20",
            (tri_adf, tri_aef, ad, ae, df, ef, af),
        ),
        ProofStep(
            8,
            "Since all three corresponding sides are equal, triangles ADF "
            "and AEF are congruent, so angle DAF = angle EAF.",
            "Proposition I.8",
            (tri_adf, tri_aef, angle_daf, angle_eaf),
        ),
        ProofStep(
            9,
            "Therefore, segment AF bisects angle BAC "
            "(angle BAF = angle CAF).",
            "Conclusion",
            (af, angle_daf, angle_eaf),
        ),
    ]


def proposition_i_10(
    a: Point,
    b: Point,
    *,
    choose_second: bool = False,
) -> list[ProofStep]:
    """Bisect a finite straight line segment AB."""
    ab = postulate_1(a, b)
    i1_steps = proposition_i_1(a, b, choose_second=choose_second)
    c_element = i1_steps[3].elements[0]
    assert isinstance(c_element, Point)
    c = c_element
    tri_abc = i1_steps[-1].elements[0]
    assert isinstance(tri_abc, Triangle)

    i9_steps = proposition_i_9(c, a, b)
    tri_def_element = i9_steps[4].elements[1]
    assert isinstance(tri_def_element, Triangle)
    f = tri_def_element.vertices[2]
    cf = postulate_1(c, f)
    line_ab = postulate_2(ab)
    line_cf = postulate_2(cf)
    d = line_ab.intersection_with(line_cf)
    if d is None:
        raise ValueError("The angle bisector does not meet segment AB.")
    ad = postulate_1(a, d)
    bd = postulate_1(b, d)
    cd = postulate_1(c, d)
    ac = postulate_1(a, c)
    bc = postulate_1(b, c)
    angle_acd = Angle(a, c, d)
    angle_bcd = Angle(b, c, d)
    tri_acd = Triangle(a, c, d)
    tri_bcd = Triangle(b, c, d)

    proposition_i_4(c, a, d, c, b, d)

    return [
        ProofStep(
            1,
            "Given finite straight line AB.",
            "Given",
            (a, b, ab),
        ),
        ProofStep(
            2,
            "Construct equilateral triangle ABC on segment AB.",
            "Proposition I.1",
            (c, tri_abc),
        ),
        ProofStep(
            3,
            "Bisect angle ACB with segment CD meeting segment AB at point D, "
            "so angle ACD = angle BCD.",
            "Proposition I.9",
            (d, cd, angle_acd, angle_bcd),
        ),
        ProofStep(
            4,
            "Compare the corresponding SAS parts of triangles ACD and BCD: "
            "AC = BC, CD is common, and included angles ACD and BCD are equal.",
            "Definition 20, Proposition I.9",
            (tri_acd, tri_bcd, ac, bc, cd, angle_acd, angle_bcd),
        ),
        ProofStep(
            5,
            "Since two sides and the included angle are equal respectively, "
            "triangles ACD and BCD are congruent, so AD = BD.",
            "Proposition I.4",
            (tri_acd, tri_bcd, ad, bd),
        ),
        ProofStep(
            6,
            "Therefore, point D bisects the finite straight line AB "
            "(AD = BD).",
            "Conclusion",
            (d, ad, bd),
        ),
    ]


def proposition_i_11(
    a: Point,
    b: Point,
    c: Point,
    *,
    choose_second: bool = False,
) -> list[ProofStep]:
    """Draw a perpendicular to AB from C, where C lies strictly on AB."""
    ab = postulate_1(a, b)
    ac = postulate_1(a, c)
    bc = postulate_1(b, c)
    ca_length = ac.length
    cb_length = bc.length
    cross = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (
        c.x - a.x
    )
    if not is_close(cross, 0.0):
        raise ValueError("Point C must lie on segment AB.")
    if not (
        (c.x - a.x) * (b.x - c.x)
        + (c.y - a.y) * (b.y - c.y)
        > 0.0
    ):
        raise ValueError("Point C must lie strictly between A and B.")

    toward_a = (
        (a.x - c.x) / ca_length,
        (a.y - c.y) / ca_length,
    )
    distance = 0.5 * min(ca_length, cb_length)
    d = Point(
        c.x + distance * toward_a[0],
        c.y + distance * toward_a[1],
    )
    cd = postulate_1(c, d)

    i3_steps = proposition_i_3(c, b, d, c)
    e_element = i3_steps[3].elements[0]
    assert isinstance(e_element, Point)
    e = e_element
    ce = postulate_1(c, e)
    de = postulate_1(d, e)

    i1_steps = proposition_i_1(d, e, choose_second=choose_second)
    f_element = i1_steps[3].elements[0]
    assert isinstance(f_element, Point)
    f = f_element
    tri_def = i1_steps[-1].elements[0]
    assert isinstance(tri_def, Triangle)
    fc = postulate_1(f, c)
    df = postulate_1(d, f)
    ef = postulate_1(e, f)
    tri_dcf = Triangle(d, c, f)
    tri_ecf = Triangle(e, c, f)
    angle_dcf = Angle(d, c, f)
    angle_ecf = Angle(e, c, f)

    proposition_i_8(d, c, f, e, c, f)

    return [
        ProofStep(
            1,
            "Given straight line AB and point C lying on it.",
            "Given",
            (a, b, c, ab),
        ),
        ProofStep(
            2,
            "Choose a point D on segment AC, giving segment CD.",
            "Construction",
            (d, cd),
        ),
        ProofStep(
            3,
            "Cut off segment CE from CB equal to CD.",
            "Proposition I.3",
            (e, ce),
        ),
        ProofStep(
            4,
            "Construct equilateral triangle DEF on segment DE.",
            "Proposition I.1",
            (f, tri_def),
        ),
        ProofStep(
            5,
            "Draw segment FC.",
            "Postulate 1",
            (fc,),
        ),
        ProofStep(
            6,
            "Compare the corresponding sides of triangles DCF and ECF: "
            "CD = CE, FC is common, and DF = EF.",
            "Proposition I.3, Definition 20",
            (tri_dcf, tri_ecf, cd, ce, df, ef, fc),
        ),
        ProofStep(
            7,
            "Since all three corresponding sides are equal, triangles DCF "
            "and ECF are congruent, so the adjacent angles are equal: "
            "angle DCF = angle ECF.",
            "Proposition I.8",
            (tri_dcf, tri_ecf, angle_dcf, angle_ecf),
        ),
        ProofStep(
            8,
            "Since straight line FC stands on straight line AB and makes "
            "the adjacent angles equal, both angles are right angles.",
            "Definition 10",
            (ab, fc, angle_dcf, angle_ecf),
        ),
        ProofStep(
            9,
            "Therefore, FC is drawn at right angles to AB from point C.",
            "Conclusion",
            (fc, angle_dcf, angle_ecf),
        ),
    ]


def proposition_i_12(
    a: Point,
    b: Point,
    c: Point,
) -> list[ProofStep]:
    """Draw a perpendicular to a line from a point not lying on it."""
    line_ab = postulate_2(postulate_1(a, b))
    signed_c = line_ab.a * c.x + line_ab.b * c.y + line_ab.c
    if is_close(signed_c, 0.0):
        raise ValueError("Point C must not lie on straight line AB.")

    direction_x, direction_y = b.x - a.x, b.y - a.y
    direction_length = math.hypot(direction_x, direction_y)
    along_x = direction_x / direction_length
    along_y = direction_y / direction_length
    normal_x, normal_y = -along_y, along_x
    offset = max(0.5, abs(signed_c))
    d = Point(
        c.x - 2.0 * signed_c * normal_x + 0.25 * offset * along_x,
        c.y - 2.0 * signed_c * normal_y + 0.25 * offset * along_y,
    )
    circle_c = postulate_3(c, c.distance_to(d))
    intersections = intersect_line_circle(line_ab, circle_c)
    if len(intersections) != 2:
        raise ValueError("The chosen circle must meet straight line AB twice.")
    e, g = intersections
    eg = postulate_1(e, g)

    i10_steps = proposition_i_10(e, g)
    h_element = i10_steps[5].elements[0]
    assert isinstance(h_element, Point)
    h = h_element
    eh = postulate_1(e, h)
    gh = postulate_1(g, h)
    ce = postulate_1(c, e)
    ch = postulate_1(c, h)
    cg = postulate_1(c, g)
    tri_ceh = Triangle(c, e, h)
    tri_cgh = Triangle(c, g, h)
    angle_che = Angle(c, h, e)
    angle_chg = Angle(c, h, g)

    proposition_i_8(c, e, h, c, g, h)

    return [
        ProofStep(
            1,
            "Given straight line AB and point C not lying on it.",
            "Given",
            (line_ab, c),
        ),
        ProofStep(
            2,
            "Choose a point D on the opposite side of straight line AB "
            "from C.",
            "Construction",
            (d,),
        ),
        ProofStep(
            3,
            "Draw a circle centered at C with radius CD.",
            "Postulate 3",
            (circle_c,),
        ),
        ProofStep(
            4,
            "Mark points E and G where the circle cuts straight line AB.",
            "Line-circle intersection (implicit in Euclid)",
            (e, g, eg),
        ),
        ProofStep(
            5,
            "Bisect finite segment EG at point H, so EH = GH.",
            "Proposition I.10",
            (h, eh, gh),
        ),
        ProofStep(
            6,
            "Draw segments CE, CH, and CG.",
            "Postulate 1",
            (ce, ch, cg),
        ),
        ProofStep(
            7,
            "Compare the corresponding sides of triangles CEH and CGH: "
            "EH = GH, CH is common, and CE = CG.",
            "Proposition I.10, Definition 15",
            (tri_ceh, tri_cgh, eh, gh, ce, cg, ch),
        ),
        ProofStep(
            8,
            "Since all three corresponding sides are equal, triangles CEH "
            "and CGH are congruent, so the adjacent angles are equal: "
            "angle CHE = angle CHG.",
            "Proposition I.8",
            (tri_ceh, tri_cgh, angle_che, angle_chg),
        ),
        ProofStep(
            9,
            "Since straight line CH stands on straight line AB and makes "
            "the adjacent angles equal, both angles are right angles.",
            "Definition 10",
            (line_ab, ch, angle_che, angle_chg),
        ),
        ProofStep(
            10,
            "Therefore, CH is drawn perpendicular to straight line AB "
            "from point C.",
            "Conclusion",
            (ch, angle_che, angle_chg),
        ),
    ]


def proposition_i_13(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
) -> list[ProofStep]:
    """Prove that two adjacent angles formed on a straight line sum to two right angles."""
    cd = postulate_1(c, d)
    ab = postulate_1(a, b)
    line_cd = postulate_2(cd)
    cross = (d.x - c.x) * (b.y - c.y) - (d.y - c.y) * (
        b.x - c.x
    )
    if not is_close(cross, 0.0):
        raise ValueError("Point B must lie on straight line CD.")
    if not (
        (b.x - c.x) * (d.x - b.x)
        + (b.y - c.y) * (d.y - b.y)
        > 0.0
    ):
        raise ValueError("Point B must lie strictly between C and D.")
    if is_close(line_cd.a * a.x + line_cd.b * a.y + line_cd.c, 0.0):
        raise ValueError("Point A must not lie on straight line CD.")

    angle_cba = Angle(c, b, a)
    angle_abd = Angle(a, b, d)
    if angle_cba.is_right_angle:
        return [
            ProofStep(
                1,
                "Given straight line AB standing on straight line CD at "
                "point B.",
                "Given",
                (cd, ab, b, angle_cba, angle_abd),
            ),
            ProofStep(
                2,
                "Angle CBA is already a right angle, so the adjacent angles "
                "CBA and ABD together equal two right angles.",
                "Definition 10",
                (cd, ab, angle_cba, angle_abd),
            ),
        ]


    proof_c, proof_d = (d, c) if angle_cba.measure > angle_abd.measure else (
        c,
        d,
    )
    i11_steps = proposition_i_11(proof_c, proof_d, b)
    e_element = i11_steps[3].elements[0]
    assert isinstance(e_element, Point)
    e = e_element
    cross_cd_a = (proof_d.x - proof_c.x) * (a.y - proof_c.y) - (
        proof_d.y - proof_c.y
    ) * (a.x - proof_c.x)
    cross_cd_e = (proof_d.x - proof_c.x) * (e.y - proof_c.y) - (
        proof_d.y - proof_c.y
    ) * (e.x - proof_c.x)
    if cross_cd_a * cross_cd_e < 0.0:
        i11_steps = proposition_i_11(
            proof_c,
            proof_d,
            b,
            choose_second=True,
        )
        e_element = i11_steps[3].elements[0]
        assert isinstance(e_element, Point)
        e = e_element
    be = postulate_1(b, e)
    angle_cbe = Angle(proof_c, b, e)
    angle_ebd = Angle(e, b, proof_d)
    proof_angle_cba = Angle(proof_c, b, a)
    proof_angle_abd = Angle(a, b, proof_d)
    angle_abe = Angle(a, b, e)

    return [
        ProofStep(
            1,
            "Given straight line AB standing on straight line CD at point "
            "B, forming adjacent angles CBA and ABD.",
            "Given",
            (cd, ab, b, angle_cba, angle_abd),
        ),
        ProofStep(
            2,
            "Erect perpendicular BE to CD from point B on the same side of "
            "CD as A.",
            "Proposition I.11",
            (e, be),
        ),
        ProofStep(
            3,
            "Since BE is perpendicular to CD, angles CBE and EBD are two "
            "right angles.",
            "Definition 10",
            (cd, be, angle_cbe, angle_ebd),
        ),
        ProofStep(
            4,
            "Since ray BA lies between BC and BE, angle CBE = angle CBA + "
            "angle ABE; adding angle EBD to both gives CBE + EBD = CBA + "
            "ABE + EBD.",
            "Common Notion 2",
            (angle_cbe, proof_angle_cba, angle_abe, angle_ebd),
        ),
        ProofStep(
            5,
            "Since ray BE lies between BA and BD, angle ABD = angle ABE + "
            "angle EBD; adding angle CBA to both gives ABD + CBA = ABE + "
            "EBD + CBA.",
            "Common Notion 2",
            (proof_angle_abd, angle_abe, angle_ebd, proof_angle_cba),
        ),
        ProofStep(
            6,
            "Both sums equal the same three angles, so CBE + EBD = CBA + "
            "ABD.",
            "Common Notion 1",
            (angle_cbe, angle_ebd, proof_angle_cba, proof_angle_abd),
        ),
        ProofStep(
            7,
            "Since CBE and EBD are two right angles, the adjacent angles "
            "CBA and ABD together equal two right angles.",
            "Conclusion",
            (cd, ab, angle_cba, angle_abd),
        ),
    ]


def proposition_i_14(
    a: Point,
    b: Point,
    c: Point,
    d: Point,
) -> list[ProofStep]:
    """Prove that opposite rays with adjacent angles summing to two right angles are collinear."""
    ab = postulate_1(a, b)
    bc = postulate_1(b, c)
    bd = postulate_1(b, d)
    angle_abc = Angle(a, b, c)
    angle_abd = Angle(a, b, d)

    if a == b or b == c or b == d:
        raise ValueError("A, B, C, and D must have distinct ray endpoints.")
    ab_direction = (b.x - a.x, b.y - a.y)
    c_cross = ab_direction[0] * (c.y - a.y) - ab_direction[1] * (
        c.x - a.x
    )
    d_cross = ab_direction[0] * (d.y - a.y) - ab_direction[1] * (
        d.x - a.x
    )
    if is_close(c_cross, 0.0) or is_close(d_cross, 0.0):
        raise ValueError("C and D must lie strictly off line AB.")
    if c_cross * d_cross >= 0.0:
        raise ValueError("C and D must lie on opposite sides of line AB.")
    if not is_close(angle_abc.measure + angle_abd.measure, math.pi):
        raise ValueError(
            "Angles ABC and ABD must together equal two right angles."
        )

    u_ba = (
        (a.x - b.x) / ab.length,
        (a.y - b.y) / ab.length,
    )
    u_bd = (
        (d.x - b.x) / bd.length,
        (d.y - b.y) / bd.length,
    )
    e = Point(
        b.x + bd.length * (0.75 * u_bd[0] + 0.25 * u_ba[0]),
        b.y + bd.length * (0.75 * u_bd[1] + 0.25 * u_ba[1]),
    )
    be = postulate_1(b, e)
    angle_abe = Angle(a, b, e)
    cd = postulate_1(c, d)

    return [
        ProofStep(
            1,
            "Given straight line AB, point B on it, and straight lines BC "
            "and BD lying on opposite sides of AB such that angle ABC + "
            "angle ABD equals two right angles.",
            "Given",
            (ab, bc, bd, b, angle_abc, angle_abd),
        ),
        ProofStep(
            2,
            "Assume for contradiction that BD is not in a straight line "
            "with CB; let BE be a distinct hypothetical ray in a straight "
            "line with CB on the same side of AB as D.",
            "Assumption (Reductio ad absurdum)",
            (e, be),
        ),
        ProofStep(
            3,
            "Since straight line AB stands on the supposed straight line "
            "CBE, the adjacent angles ABC and ABE together equal two right "
            "angles.",
            "Proposition I.13 (hypothetical)",
            (ab, bc, be, angle_abc, angle_abe),
        ),
        ProofStep(
            4,
            "Since angle ABC + angle ABD also equals two right angles and "
            "all right angles are equal, angle ABC + angle ABE = angle ABC "
            "+ angle ABD.",
            "Postulate 4, Common Notion 1",
            (angle_abc, angle_abe, angle_abd),
        ),
        ProofStep(
            5,
            "Subtract the common angle ABC from both sides to obtain "
            "angle ABE = angle ABD.",
            "Common Notion 3",
            (angle_abe, angle_abd),
        ),
        ProofStep(
            6,
            "Contradiction: BE lies strictly between BA and BD, so angle "
            "ABE is strictly smaller than angle ABD.",
            "Common Notion 5",
            (angle_abe, angle_abd),
        ),
        ProofStep(
            7,
            "Reject the assumption: no ray other than BD can be in a straight "
            "line with CB; therefore BC and BD lie in a single straight line.",
            "Conclusion",
            (ab, bc, bd, cd),
        ),
    ]
