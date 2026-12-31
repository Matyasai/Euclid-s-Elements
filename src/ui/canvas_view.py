"""Responsive proof-step geometry renderer with pan, zoom, and fitting."""

import math
import tkinter as tk

from domain.propositions import ProofStep
from math_framework.geometry import Angle, Circle, Line, Point, Segment, Triangle

from .theme import ACCENT, AMBER, BORDER, CANVAS, INK, MUTED, ROSE, TEAL
from .viewport import Viewport, fit_proof


POINT_LABELS: tuple[str, ...] = ("A", "B", "C", "D", "G", "L")


class ProofCanvas(tk.Canvas):
    """Draw cumulative proof geometry with pan, zoom, and fit controls."""

    def __init__(self, master: tk.Misc, **kwargs: object) -> None:
        """Create a responsive proof canvas."""
        super().__init__(
            master,
            background=CANVAS,
            highlightthickness=1,
            highlightbackground=BORDER,
            cursor="crosshair",
            **kwargs,
        )
        self.steps: list[ProofStep] = []
        self.current_step = 0
        self.named_points: tuple[Point, ...] = ()
        self.point_labels = POINT_LABELS
        self.viewport: Viewport | None = None
        self.base_viewport: Viewport | None = None
        self.show_grid = tk.BooleanVar(self, value=False)
        self.coordinate_var = tk.StringVar(self, value="x: 0.00  y: 0.00")
        self._pan_start: tuple[int, int] | None = None
        self.bind("<Configure>", self._on_configure)
        self.bind("<MouseWheel>", self._on_wheel)
        self.bind("<Button-4>", self._on_wheel)
        self.bind("<Button-5>", self._on_wheel)
        self.bind("<ButtonPress-1>", self._start_pan)
        self.bind("<B1-Motion>", self._pan)
        self.bind("<ButtonRelease-1>", self._end_pan)
        self.bind("<Motion>", self._update_coordinate)

    def set_proof(
        self,
        steps: list[ProofStep],
        current_step: int = 0,
        named_points: tuple[Point, ...] = (),
        point_labels: tuple[str, ...] = POINT_LABELS,
    ) -> None:
        """Replace the proof and fit it to the available canvas."""
        self.steps = steps
        self.current_step = min(max(current_step, 0), len(steps))
        self.named_points = named_points
        self.point_labels = point_labels
        self.fit()

    def set_step(self, current_step: int) -> None:
        """Show all proof geometry through a one-based step index."""
        self.current_step = min(max(current_step, 0), len(self.steps))
        self.redraw()

    def fit(self) -> None:
        """Reframe every finite proof shape with comfortable padding."""
        width, height = self.winfo_width(), self.winfo_height()
        if width < 40 or height < 40:
            return
        self.base_viewport = fit_proof(self.steps, width, height)
        self.viewport = self.base_viewport
        self.redraw()

    def zoom(self, factor: float, sx: float | None = None,
             sy: float | None = None) -> None:
        """Zoom around the requested canvas cursor position."""
        if self.viewport is None:
            return
        width, height = self.winfo_width(), self.winfo_height()
        sx = width / 2 if sx is None else sx
        sy = height / 2 if sy is None else sy
        before = self.viewport.to_math(sx, sy)
        scale = max(self.viewport.scale * factor, 1e-9)
        self.viewport = Viewport(
            width=width,
            height=height,
            center_x=before.x - (sx - width / 2) / scale,
            center_y=before.y + (sy - height / 2) / scale,
            scale=scale,
        )
        self.redraw()

    def _on_wheel(self, event: tk.Event) -> str:
        """Zoom at the pointer for Windows, macOS, and Linux."""
        delta = getattr(event, "delta", 0)
        if getattr(event, "num", None) == 4:
            factor = 1.12
        elif getattr(event, "num", None) == 5:
            factor = 1 / 1.12
        else:
            factor = 1.12 if delta > 0 else 1 / 1.12
        self.zoom(factor, event.x, event.y)
        return "break"

    def _start_pan(self, event: tk.Event) -> None:
        """Begin drag-panning the proof."""
        self._pan_start = (event.x, event.y)
        self.configure(cursor="fleur")

    def _pan(self, event: tk.Event) -> None:
        """Move the proof with the pointer."""
        if self._pan_start is None or self.viewport is None:
            return
        sx, sy = self._pan_start
        dx, dy = event.x - sx, event.y - sy
        self.viewport = Viewport(
            self.viewport.width,
            self.viewport.height,
            self.viewport.center_x - dx / self.viewport.scale,
            self.viewport.center_y + dy / self.viewport.scale,
            self.viewport.scale,
        )
        self._pan_start = (event.x, event.y)
        self.redraw()

    def _end_pan(self, _event: tk.Event) -> None:
        """End drag-panning."""
        self._pan_start = None
        self.configure(cursor="crosshair")

    def _update_coordinate(self, event: tk.Event) -> None:
        """Publish the live world coordinate under the pointer."""
        if self.viewport is None:
            return
        point = self.viewport.to_math(event.x, event.y)
        self.coordinate_var.set(f"x: {point.x:.2f}  y: {point.y:.2f}")

    def _on_configure(self, _event: tk.Event) -> None:
        """Redraw while preserving the current user pan and zoom."""
        if self.base_viewport is None:
            self.fit()
        else:
            self.redraw()

    def redraw(self) -> None:
        """Render grid, shapes, highlights, angles, and label halos in order."""
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if width < 40 or height < 40 or not self.steps or self.current_step == 0:
            return
        viewport = self.viewport or fit_proof(self.steps, width, height)
        self.viewport = viewport
        if self.show_grid.get():
            self._draw_grid(viewport)
        visible = self.steps[: self.current_step]
        labels = self._point_labels(
            visible, self.named_points, self.point_labels
        )
        for index, step in enumerate(visible, start=1):
            active = index == self.current_step
            hypothetical = any(
                word in (step.description + step.justification).lower()
                for word in ("assum", "hypothetical", "contradiction")
            )
            for shape in step.elements:
                if isinstance(shape, Triangle):
                    self._draw_triangle(
                        shape, viewport, active, hypothetical
                    )
        for index, step in enumerate(visible, start=1):
            active = index == self.current_step
            hypothetical = any(
                word in (step.description + step.justification).lower()
                for word in ("assum", "hypothetical", "contradiction")
            )
            color = (
                ROSE if hypothetical and active else
                ACCENT if active else MUTED
            )
            width_px = 2.8 if active else 1.2
            dashed = hypothetical or not active
            for shape in step.elements:
                if not isinstance(shape, Triangle):
                    self._draw_shape(
                        shape, viewport, color, width_px, labels, dashed
                    )
        for index, step in enumerate(visible, start=1):
            active = index == self.current_step
            color = ACCENT if active else MUTED
            for shape in step.elements:
                if isinstance(shape, Angle):
                    self._draw_angle(shape, viewport, color, 2.2 if active else 1.2)
        self._draw_label_halos(viewport, labels)

    def _draw_grid(self, viewport: Viewport) -> None:
        """Draw subtle coordinate grid lines and axes."""
        min_x, min_y, max_x, max_y = viewport.bounds
        spacing = 1.0
        x = math.floor(min_x / spacing) * spacing
        while x <= max_x:
            sx, _ = viewport.to_canvas(Point(x, 0.0))
            self.create_line(sx, 0, sx, self.winfo_height(),
                             fill="#EDF1F5", width=1)
            x += spacing
        y = math.floor(min_y / spacing) * spacing
        while y <= max_y:
            _, sy = viewport.to_canvas(Point(0.0, y))
            self.create_line(0, sy, self.winfo_width(), sy,
                             fill="#EDF1F5", width=1)
            y += spacing
        if min_x <= 0 <= max_x:
            sx, _ = viewport.to_canvas(Point(0.0, 0.0))
            self.create_line(sx, 0, sx, self.winfo_height(),
                             fill=BORDER, width=1)
        if min_y <= 0 <= max_y:
            _, sy = viewport.to_canvas(Point(0.0, 0.0))
            self.create_line(0, sy, self.winfo_width(), sy,
                             fill=BORDER, width=1)

    def _draw_triangle(
        self, triangle: Triangle, viewport: Viewport, active: bool,
        hypothetical: bool,
    ) -> None:
        """Draw a softly shaded triangle without obscuring its edges."""
        coordinates = [
            coordinate
            for point in triangle.vertices
            for coordinate in viewport.to_canvas(point)
        ]
        fill = "#FEE2E2" if hypothetical else "#DBEAFE"
        self.create_polygon(
            *coordinates,
            fill=fill if active else "#F8FAFC",
            stipple="gray12" if active else "gray25",
            outline=ROSE if hypothetical and active else ACCENT if active else MUTED,
            width=2.8 if active else 1.2,
        )

    @staticmethod
    def _point_labels(
        steps: list[ProofStep], named_points: tuple[Point, ...],
        label_names: tuple[str, ...],
    ) -> list[tuple[Point, str]]:
        """Assign stable labels to given and constructed points."""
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
                        label = label_names[index] if index < len(label_names) else f"P{index + 1}"
                        labels.append((point, label))
        return labels

    def _draw_shape(
        self, shape: Point | Segment | Circle | Line | Triangle | Angle,
        viewport: Viewport, color: str, width: float,
        labels: list[tuple[Point, str]], dashed: bool,
    ) -> None:
        """Draw one supported geometry value."""
        if isinstance(shape, Point):
            self._draw_point(shape, viewport, color)
        elif isinstance(shape, Segment):
            self._draw_segment(shape, viewport, color, width, dashed)
        elif isinstance(shape, Circle):
            cx, cy = viewport.to_canvas(shape.center)
            radius = shape.radius * viewport.scale
            self.create_oval(
                cx - radius, cy - radius, cx + radius, cy + radius,
                outline=color, width=width, dash=(7, 4),
            )
            self._draw_point(shape.center, viewport, color)
        elif isinstance(shape, Line):
            clipped = self._clip_line(shape, viewport)
            if clipped is not None:
                start, end = clipped
                self.create_line(
                    *viewport.to_canvas(start), *viewport.to_canvas(end),
                    fill=color, width=max(width - 0.5, 1), dash=(8, 5),
                )

    def _draw_angle(
        self, angle: Angle, viewport: Viewport, color: str, width: float,
    ) -> None:
        """Draw a right-angle square or minor included-angle arc."""
        vx, vy = viewport.to_canvas(angle.vertex)
        radius = min(
            angle.vertex.distance_to(angle.p1),
            angle.vertex.distance_to(angle.p2),
        ) * viewport.scale * 0.25
        radius = max(min(radius, 18.0), 5.0)
        if angle.is_right_angle:
            p1 = math.atan2(
                angle.p1.y - angle.vertex.y,
                angle.p1.x - angle.vertex.x,
            )
            p2 = math.atan2(
                angle.p2.y - angle.vertex.y,
                angle.p2.x - angle.vertex.x,
            )
            base = min(p1, p2)
            if abs(p2 - p1) > math.pi:
                base = max(p1, p2)
            points = [
                (vx + math.cos(base) * radius,
                 vy - math.sin(base) * radius),
                (vx + math.cos(base) * radius + math.cos(base + math.pi / 2) * radius,
                 vy - math.sin(base) * radius - math.sin(base + math.pi / 2) * radius),
                (vx + math.cos(base + math.pi / 2) * radius,
                 vy - math.sin(base + math.pi / 2) * radius),
            ]
            self.create_line(*[value for point in points for value in point],
                             fill=color, width=width)
            return
        a1 = math.degrees(math.atan2(
            angle.p1.y - angle.vertex.y,
            angle.p1.x - angle.vertex.x,
        ))
        a2 = math.degrees(math.atan2(
            angle.p2.y - angle.vertex.y,
            angle.p2.x - angle.vertex.x,
        ))
        diff = (a2 - a1) % 360
        start, extent = (
            (a2, 360 - diff) if diff > 180 else (a1, diff)
        )
        self.create_arc(
            vx - radius, vy - radius, vx + radius, vy + radius,
            start=start, extent=extent, style=tk.ARC,
            outline=color, width=width,
        )

    def _draw_point(
        self, point: Point, viewport: Viewport, color: str,
    ) -> None:
        """Render a point marker."""
        sx, sy = viewport.to_canvas(point)
        self.create_oval(
            sx - 4, sy - 4, sx + 4, sy + 4,
            fill=color, outline=CANVAS, width=1,
        )

    def _draw_segment(
        self, segment: Segment, viewport: Viewport, color: str,
        width: float, dashed: bool,
    ) -> None:
        """Render a finite segment."""
        start, end = (
            viewport.to_canvas(point) for point in segment.points
        )
        self.create_line(
            *start, *end, fill=color, width=width, capstyle=tk.ROUND,
            dash=(6, 4) if dashed else None,
        )
        for point in segment.points:
            self._draw_point(point, viewport, color)

    def _draw_label_halos(
        self, viewport: Viewport, labels: list[tuple[Point, str]],
    ) -> None:
        """Render readable pill backgrounds and labels."""
        for point, label in labels:
            sx, sy = viewport.to_canvas(point)
            text_x, text_y = sx + 11, sy - 11
            self.create_rectangle(
                text_x - 3, text_y - 8, text_x + 8 * len(label) + 3,
                text_y + 8, fill=CANVAS, outline="#E2E8F0",
            )
            self.create_text(
                text_x, text_y, anchor="w", text=label,
                fill=INK, font=("TkDefaultFont", 10, "bold"),
            )

    @staticmethod
    def _clip_line(
        line: Line, viewport: Viewport,
    ) -> tuple[Point, Point] | None:
        """Clip an infinite line to the visible world bounds."""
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
