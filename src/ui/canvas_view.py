"""Responsive proof-step geometry renderer."""

import math
import tkinter as tk

from domain.propositions import ProofStep
from math_framework.geometry import Angle, Circle, Line, Point, Segment, Triangle

from .viewport import Viewport, fit_proof

POINT_LABELS: tuple[str, ...] = ("A", "B", "C", "D", "G", "L")


class ProofCanvas(tk.Canvas):
    """Draw cumulative proof geometry with the current step emphasized."""

    def __init__(self, master: tk.Misc, **kwargs: object) -> None:
        """Create a responsive canvas for proof construction steps."""
        super().__init__(
            master,
            background="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#D8DCE3",
            **kwargs,
        )
        self.steps: list[ProofStep] = []
        self.current_step = 0
        self.named_points: tuple[Point, ...] = ()
        self.point_labels = POINT_LABELS
        self.bind("<Configure>", self._on_configure)

    def set_proof(
        self,
        steps: list[ProofStep],
        current_step: int = 0,
        named_points: tuple[Point, ...] = (),
        point_labels: tuple[str, ...] = POINT_LABELS,
    ) -> None:
        """Replace the rendered proof and redraw through the requested step."""
        self.steps = steps
        self.current_step = min(max(current_step, 0), len(steps))
        self.named_points = named_points
        self.point_labels = point_labels
        self.redraw()

    def set_step(self, current_step: int) -> None:
        """Show all proof geometry through a one-based step index."""
        self.current_step = min(max(current_step, 0), len(self.steps))
        self.redraw()

    def _on_configure(self, _event: tk.Event) -> None:
        """Redraw when the canvas size changes."""
        self.redraw()

    def redraw(self) -> None:
        """Render completed steps muted and the current step with emphasis."""
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if width < 40 or height < 40 or not self.steps or self.current_step == 0:
            return
        visible_steps = self.steps[: self.current_step]
        viewport = fit_proof(self.steps, width, height)
        point_labels = self._point_labels(
            visible_steps, self.named_points, self.point_labels
        )
        for index, step in enumerate(visible_steps, start=1):
            current = index == self.current_step
            color = "#2563EB" if current else "#A9B6C8"
            width_px = 2.7 if current else 1.3
            highlighted_triangle_drawn = False
            for shape in step.elements:
                dashed = (
                    current
                    and isinstance(shape, Triangle)
                    and highlighted_triangle_drawn
                )
                self._draw_shape(
                    shape, viewport, color, width_px, point_labels, dashed
                )
                if current and isinstance(shape, Triangle):
                    highlighted_triangle_drawn = True

    @staticmethod
    def _point_labels(
        steps: list[ProofStep],
        named_points: tuple[Point, ...] = (),
        label_names: tuple[str, ...] = POINT_LABELS,
    ) -> list[tuple[Point, str]]:
        """Use given point names, then label constructed points in order."""
        labels = [
            (point, label_names[index])
            for index, point in enumerate(named_points)
            if index < len(label_names)
        ]
        for step in steps:
            for shape in step.elements:
                candidates: tuple[Point, ...] = ()
                if isinstance(shape, Point):
                    candidates = (shape,)
                elif isinstance(shape, Segment):
                    candidates = shape.points
                elif isinstance(shape, Circle):
                    candidates = (shape.center,)
                elif isinstance(shape, Triangle):
                    candidates = shape.vertices
                for point in candidates:
                    if not any(point == known for known, _ in labels):
                        index = len(labels)
                        label = (
                            label_names[index]
                            if index < len(label_names)
                            else f"P{index + 1}"
                        )
                        labels.append((point, label))
        return labels

    def _draw_shape(
        self,
        shape: Point | Segment | Circle | Line | Triangle | Angle,
        viewport: Viewport,
        color: str,
        width: float,
        labels: list[tuple[Point, str]],
        dashed: bool = False,
    ) -> None:
        """Draw one supported geometry value in canvas coordinates."""
        if isinstance(shape, Point):
            self._draw_point(shape, viewport, color, labels)
        elif isinstance(shape, Segment):
            self._draw_segment(shape, viewport, color, width, labels)
        elif isinstance(shape, Circle):
            cx, cy = viewport.to_canvas(shape.center)
            radius = shape.radius * viewport.scale
            self.create_oval(
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius,
                outline=color,
                width=width,
            )
            self._draw_point(shape.center, viewport, color, labels)
        elif isinstance(shape, Triangle):
            coordinates = [
                viewport.to_canvas(point) for point in shape.vertices
            ]
            self.create_polygon(
                *(coordinate for point in coordinates for coordinate in point),
                fill="",
                outline=color,
                width=width,
                dash=(5, 3) if dashed else None,
            )
            for point in shape.vertices:
                self._draw_point(point, viewport, color, labels)
        elif isinstance(shape, Angle):
            self._draw_angle(shape, viewport, color, width)
        elif isinstance(shape, Line):
            clipped = self._clip_line(shape, viewport)
            if clipped is not None:
                start, end = clipped
                self.create_line(
                    *viewport.to_canvas(start),
                    *viewport.to_canvas(end),
                    fill=color,
                    width=width,
                )

    def _draw_angle(
        self,
        angle: Angle,
        viewport: Viewport,
        color: str,
        width: float,
    ) -> None:
        """Draw the minor included-angle arc around its vertex."""
        vertex_x, vertex_y = viewport.to_canvas(angle.vertex)
        radius = min(
            angle.vertex.distance_to(angle.p1),
            angle.vertex.distance_to(angle.p2),
        ) * viewport.scale * 0.28
        angle_1 = math.degrees(
            math.atan2(
                angle.p1.y - angle.vertex.y,
                angle.p1.x - angle.vertex.x,
            )
        )
        angle_2 = math.degrees(
            math.atan2(
                angle.p2.y - angle.vertex.y,
                angle.p2.x - angle.vertex.x,
            )
        )
        difference = (angle_2 - angle_1) % 360
        start, extent = (
            (angle_2, 360 - difference)
            if difference > 180
            else (angle_1, difference)
        )
        self.create_arc(
            vertex_x - radius,
            vertex_y - radius,
            vertex_x + radius,
            vertex_y + radius,
            start=start,
            extent=extent,
            style=tk.ARC,
            outline=color,
            width=width,
        )

    def _draw_point(
        self,
        point: Point,
        viewport: Viewport,
        color: str,
        labels: list[tuple[Point, str]],
    ) -> None:
        """Render a point marker and its assigned short label."""
        sx, sy = viewport.to_canvas(point)
        radius = 4
        self.create_oval(
            sx - radius,
            sy - radius,
            sx + radius,
            sy + radius,
            fill=color,
            outline=color,
        )
        label = " / ".join(
            name for known, name in labels if point == known
        )
        if label:
            self.create_text(
                sx + 10,
                sy - 10,
                anchor="sw",
                text=label,
                fill="#1F2937",
                font=("TkDefaultFont", 10, "bold"),
            )

    def _draw_segment(
        self,
        segment: Segment,
        viewport: Viewport,
        color: str,
        width: float,
        labels: list[tuple[Point, str]],
    ) -> None:
        """Render a finite segment between its endpoints."""
        start, end = (viewport.to_canvas(point) for point in segment.points)
        self.create_line(*start, *end, fill=color, width=width, capstyle=tk.ROUND)
        for point in segment.points:
            self._draw_point(point, viewport, color, labels)

    @staticmethod
    def _clip_line(
        line: Line, viewport: Viewport
    ) -> tuple[Point, Point] | None:
        """Clip an infinite line to the visible world-coordinate rectangle."""
        min_x, min_y, max_x, max_y = viewport.bounds
        candidates: list[Point] = []
        if abs(line.b) > 1e-12:
            for x in (min_x, max_x):
                y = -(line.a * x + line.c) / line.b
                if min_y - 1e-9 <= y <= max_y + 1e-9:
                    candidates.append(Point(x, y))
        if abs(line.a) > 1e-12:
            for y in (min_y, max_y):
                x = -(line.b * y + line.c) / line.a
                if min_x - 1e-9 <= x <= max_x + 1e-9:
                    candidates.append(Point(x, y))

        unique: list[Point] = []
        for point in candidates:
            if not any(point == existing for existing in unique):
                unique.append(point)
        if len(unique) < 2:
            return None
        return unique[0], unique[1]