import unittest

from domain.catalog import build_elements_graph
from domain.propositions import ProofStep, proposition_i_1
from math_framework.geometry import Angle, Circle, Line, Point, Segment, Triangle
from web.serializers import serialize_graph, serialize_proof_steps


class TestWebSerializers(unittest.TestCase):
    def test_serializes_graph_and_proposition_schemas(self):
        data = serialize_graph(build_elements_graph())

        self.assertIn("nodes", data)
        self.assertIn("layers", data)
        self.assertIn("edges", data)
        i1 = next(node for node in data["nodes"] if node["id"] == "PROP.I.1")
        self.assertTrue(i1["interactive"])
        self.assertEqual(i1["parameters"]["points"], ["A", "B"])
        i14 = next(node for node in data["nodes"] if node["id"] == "PROP.I.14")
        self.assertEqual(i14["parameters"]["points"], ["A", "B", "C", "D"])

    def test_serializes_supported_proof_elements(self):
        steps = serialize_proof_steps(
            proposition_i_1(Point(0.0, 0.0), Point(1.0, 0.0))
        )

        self.assertEqual(steps[0]["tone"], "normal")
        self.assertEqual(steps[0]["elements"][0]["kind"], "segment")
        self.assertEqual(steps[0]["elements"][0]["length"], 1.0)
        self.assertEqual(steps[-1]["elements"][0]["kind"], "triangle")

    def test_serializes_all_shape_types_and_tones(self):
        a, b, c = Point(0.0, 0.0), Point(2.0, 0.0), Point(1.0, 1.0)
        steps = serialize_proof_steps([
            ProofStep(1, "Assumption", "Hypothetical", (
                a, Segment(a, b), Circle(a, 1.0),
                Line.from_points(a, b), Angle(b, a, c),
                Triangle(a, b, c),
            )),
            ProofStep(2, "Conclusion", "Conclusion", (b,)),
        ])

        self.assertEqual(steps[0]["tone"], "hypothetical")
        self.assertEqual(steps[1]["tone"], "conclusion")
        self.assertEqual(
            {element["kind"] for element in steps[0]["elements"]},
            {"point", "segment", "circle", "line", "angle", "triangle"},
        )


if __name__ == "__main__":
    unittest.main()
