"""Coordinate transforms and proof-shape fitting for the drawing canvas."""

from dataclasses import dataclass

from domain.propositions import ProofStep
from math_framework.geometry import (
    Angle,
    Circle,
    Line,
    Point,
    Segment,
    Triangle,
)

Shape = Point | Segment | Circle | Line | Triangle | Angle


@dataclass(frozen=True)
class Viewport:
    """Map Euclidean coordinates to a uniformly scaled, Y-flipped canvas."""

    width: float
    height: float
    center_x: float
    center_y: float
    scale: float

    def to_canvas(self, point: Point) -> tuple[float, float]:
        """Convert a mathematical point into canvas pixel coordinates."""
        return (
            self.width / 2 + (point.x - self.center_x) * self.scale,
            self.height / 2 - (point.y - self.center_y) * self.scale,
        )

    def to_math(self, sx: float, sy: float) -> Point:
        """Convert canvas pixel coordinates into Euclidean coordinates."""
        return Point(
            self.center_x + (sx - self.width / 2) / self.scale,
            self.center_y - (sy - self.height / 2) / self.scale,
        )

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        """Return visible world bounds as (min_x, min_y, max_x, max_y)."""
        half_width = self.width / (2 * self.scale)
        half_height = self.height / (2 * self.scale)
        return (
            self.center_x - half_width,
            self.center_y - half_height,
            self.center_x + half_width,
            self.center_y + half_height,
        )


def _shape_bounds(shapes: list[Shape]) -> tuple[float, float, float, float]:
    """Compute finite bounds for points and bounded Euclidean shapes."""
    xs: list[float] = []
    ys: list[float] = []

    def add_point(point: Point) -> None:
        """Include a point's coordinates in the accumulated bounds."""
        xs.append(point.x)
        ys.append(point.y)

    for shape in shapes:
        if isinstance(shape, Point):
            add_point(shape)
        elif isinstance(shape, Segment):
            for point in shape.points:
                add_point(point)
        elif isinstance(shape, Circle):
            center = shape.center
            xs.extend((center.x - shape.radius, center.x + shape.radius))
            ys.extend((center.y - shape.radius, center.y + shape.radius))
        elif isinstance(shape, Triangle):
            for point in shape.vertices:
                add_point(point)
        elif isinstance(shape, Angle):
            add_point(shape.vertex)

    if not xs:
        return -1.0, -1.0, 1.0, 1.0
    return min(xs), min(ys), max(xs), max(ys)


def fit_proof(
    steps: list[ProofStep],
    width: float,
    height: float,
    padding: float = 36.0,
) -> Viewport:
    """Fit all bounded proof shapes with padding and uniform scale."""
    shapes = [
        shape
        for step in steps
        for shape in step.elements
        if isinstance(shape, (Point, Segment, Circle, Triangle, Line, Angle))
    ]
    min_x, min_y, max_x, max_y = _shape_bounds(shapes)
    if max_x - min_x < 1e-9:
        min_x -= 0.5
        max_x += 0.5
    if max_y - min_y < 1e-9:
        min_y -= 0.5
        max_y += 0.5

    safe_width = max(width, 2 * padding + 1)
    safe_height = max(height, 2 * padding + 1)
    available_width = max(safe_width - 2 * padding, 1.0)
    available_height = max(safe_height - 2 * padding, 1.0)
    scale = min(
        available_width / (max_x - min_x),
        available_height / (max_y - min_y),
    )
    return Viewport(
        width=width,
        height=height,
        center_x=(min_x + max_x) / 2,
        center_y=(min_y + max_y) / 2,
        scale=max(scale, 1e-9),
    )