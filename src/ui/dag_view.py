"""Scrollable dependency graph canvas with selectable, highlighted nodes."""

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from domain.dag import DependencyGraph, ElementNode, NodeKind


NODE_COLORS: dict[NodeKind, str] = {
    NodeKind.DEFINITION: "#E8EAFE",
    NodeKind.POSTULATE: "#E2F3EC",
    NodeKind.COMMON_NOTION: "#FFF1D6",
    NodeKind.PROPOSITION: "#FCE7EF",
}


class DagView(tk.Frame):
    """Render a layered dependency graph and report selected nodes."""

    def __init__(
        self,
        master: tk.Misc,
        graph: DependencyGraph,
        on_select: Callable[[ElementNode], None],
        **kwargs: object,
    ) -> None:
        """Create a scrollable DAG view for the supplied graph."""
        super().__init__(master, **kwargs)
        self.graph = graph
        self.on_select = on_select
        self.selected_id: str | None = None
        self.show_all_edges = tk.BooleanVar(self, value=False)
        ttk.Checkbutton(
            self,
            text="Show all edges",
            variable=self.show_all_edges,
            command=self._render,
        ).grid(row=0, column=0, columnspan=2, sticky="e", pady=(0, 5))
        self.canvas = tk.Canvas(
            self,
            background="#FFFFFF",
            highlightthickness=0,
            xscrollincrement=24,
            yscrollincrement=24,
        )
        self.x_scroll = tk.Scrollbar(
            self, orient="horizontal", command=self.canvas.xview
        )
        self.y_scroll = tk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(
            xscrollcommand=self.x_scroll.set,
            yscrollcommand=self.y_scroll.set,
        )
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.y_scroll.grid(row=1, column=1, sticky="ns")
        self.x_scroll.grid(row=2, column=0, sticky="ew")
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)
        self._render()

    def select(self, node_id: str, *, notify: bool = True) -> None:
        """Select a node, redraw related nodes, and optionally notify the app."""
        self.graph.get_node(node_id)
        self.selected_id = node_id
        self._render()
        if notify:
            self.on_select(self.graph.get_node(node_id))

    def _on_mousewheel(self, event: tk.Event) -> str:
        """Scroll the graph vertically for Windows, macOS, and Linux wheels."""
        if getattr(event, "num", None) == 4:
            self.canvas.yview_scroll(-3, "units")
        elif getattr(event, "num", None) == 5:
            self.canvas.yview_scroll(3, "units")
        else:
            delta = int(getattr(event, "delta", 0))
            if delta:
                self.canvas.yview_scroll(-1 if delta > 0 else 1, "units")
        return "break"

    def _render(self) -> None:
        """Draw centered graph columns, routed connectors, and node cards."""
        self.canvas.delete("all")
        layers = self.graph.layers()
        card_width, card_height = 230, 82
        column_gap, row_gap = 74, 26
        left, top, padding = 26.0, 26.0, 24.0
        clearance, lane_spacing = 18.0, 12.0
        positions: dict[str, tuple[float, float]] = {}
        levels: dict[str, int] = {}
        tallest_height = max(
            (
                len(layer) * card_height + max(len(layer) - 1, 0) * row_gap
                for layer in layers
            ),
            default=0,
        )

        for column, layer in enumerate(layers):
            column_height = (
                len(layer) * card_height + max(len(layer) - 1, 0) * row_gap
            )
            column_top = top + (tallest_height - column_height) / 2
            for row, node in enumerate(layer):
                x = left + column * (card_width + column_gap)
                y = column_top + row * (card_height + row_gap)
                positions[node.id] = (x, y)
                levels[node.id] = column

        max_bottom = max(
            (y + card_height for _, y in positions.values()),
            default=top,
        )
        nodes = [node for layer in layers for node in layer]
        nodes_by_id = {node.id: node for node in nodes}
        outgoing_ports: dict[str, dict[str, float]] = {}
        incoming_ports: dict[str, dict[str, float]] = {}

        for node in nodes:
            dependents = sorted(
                self.graph.dependents_of(node.id),
                key=lambda target: (
                    positions[target.id][1] + card_height / 2,
                    levels[target.id],
                    target.id,
                ),
            )
            dependencies = sorted(
                self.graph.dependencies_of(node.id),
                key=lambda source: (
                    positions[source.id][1] + card_height / 2,
                    levels[source.id],
                    source.id,
                ),
            )
            outgoing_ports[node.id] = self._spread_ports(
                node.id,
                [target.id for target in dependents],
                positions,
                card_height,
            )
            incoming_ports[node.id] = self._spread_ports(
                node.id,
                [source.id for source in dependencies],
                positions,
                card_height,
            )

        edges = [
            (nodes_by_id[dependency_id], node)
            for layer in layers
            for node in layer
            for dependency_id in node.dependencies
        ]
        active_edges = [
            (source, target)
            for source, target in edges
            if self.selected_id in (source.id, target.id)
        ]
        unrelated_edges = [
            (source, target)
            for source, target in edges
            if self.selected_id not in (source.id, target.id)
        ]
        edge_order = (
            unrelated_edges + active_edges
            if self.show_all_edges.get()
            else active_edges
        )
        lane_counts = {"above": 0, "below": 0}
        curve_y_values: list[float] = []

        for source, target in edge_order:
            source_x, source_top = positions[source.id]
            target_x = positions[target.id][0]
            x1, x2 = source_x + card_width, target_x
            y1 = outgoing_ports[source.id][target.id]
            y2 = incoming_ports[target.id][source.id]
            source_level, target_level = levels[source.id], levels[target.id]
            active = self.selected_id in (source.id, target.id)
            line_color = "#2563EB" if active else "#DCE2EA"
            line_width = 2 if active else 1
            tags = ("connector", f"edge:{source.id}:{target.id}")
            line_options: dict[str, object] = {
                "fill": line_color,
                "width": line_width,
                "arrow": tk.LAST,
                "arrowshape": (8, 10, 4),
                "smooth": True,
                "splinesteps": 24,
                "tags": tags,
            }

            if target_level - source_level == 1:
                mid_x = (x1 + x2) / 2
                self.canvas.create_line(
                    x1,
                    y1,
                    mid_x,
                    y1,
                    mid_x,
                    y2,
                    x2,
                    y2,
                    **line_options,
                )
                continue

            intermediate_nodes = [
                node
                for level in range(source_level + 1, target_level)
                for node in layers[level]
            ]
            above_y = min(
                positions[node.id][1] for node in intermediate_nodes
            ) - clearance
            below_y = max(
                positions[node.id][1] + card_height
                for node in intermediate_nodes
            ) + clearance
            source_center_y = source_top + card_height / 2
            side = (
                "above"
                if abs(source_center_y - above_y)
                <= abs(source_center_y - below_y)
                else "below"
            )
            offset = lane_counts[side] * lane_spacing
            lane_counts[side] += 1
            lane_y = above_y - offset if side == "above" else below_y + offset
            curve_y_values.append(lane_y)
            handle = min(column_gap * 0.65, (x2 - x1) / 4)
            self.canvas.create_line(
                x1,
                y1,
                x1 + handle,
                y1,
                x1 + handle,
                lane_y,
                x2 - handle,
                lane_y,
                x2 - handle,
                y2,
                x2,
                y2,
                **line_options,
            )

        related_ids: set[str] = set()
        if self.selected_id is not None:
            related_ids.update(
                node.id for node in self.graph.dependencies_of(self.selected_id)
            )
            related_ids.update(
                node.id for node in self.graph.dependents_of(self.selected_id)
            )

        for layer in layers:
            for node in layer:
                x, y = positions[node.id]
                active = node.id == self.selected_id
                related = node.id in related_ids
                outline = "#2563EB" if active else (
                    "#7AA6F7" if related else "#D8DCE3"
                )
                fill = "#DBEAFE" if active else NODE_COLORS[node.kind]
                tag = f"node:{node.id}"
                self.canvas.create_rectangle(
                    x,
                    y,
                    x + card_width,
                    y + card_height,
                    fill=fill,
                    outline=outline,
                    width=3 if active else (2 if related else 1),
                    tags=("node", tag),
                )
                self.canvas.create_text(
                    x + 14,
                    y + 15,
                    anchor="w",
                    text=node.id,
                    fill="#334155",
                    font=("TkDefaultFont", 9, "bold"),
                    tags=("node", tag),
                )
                self.canvas.create_text(
                    x + 14,
                    y + 40,
                    anchor="w",
                    width=card_width - 28,
                    text=node.title,
                    fill="#1F2937",
                    font=("TkDefaultFont", 10, "bold"),
                    tags=("node", tag),
                )
                self.canvas.tag_bind(
                    tag,
                    "<Button-1>",
                    lambda _event, node_id=node.id: self.select(node_id),
                )

        total_width = max(
            left * 2,
            left + len(layers) * (card_width + column_gap) - column_gap + left,
        )
        scroll_top = min([top, *curve_y_values]) - padding
        scroll_bottom = max([max_bottom, *curve_y_values]) + padding
        self.canvas.configure(
            scrollregion=(0, scroll_top, total_width, scroll_bottom)
        )

    @staticmethod
    def _spread_ports(
        node_id: str,
        node_ids: list[str],
        positions: dict[str, tuple[float, float]],
        card_height: float,
    ) -> dict[str, float]:
        """Evenly distribute node connection points inside its side margins."""
        if not node_ids:
            return {}
        low = positions[node_id][1] + 12
        high = positions[node_id][1] + card_height - 12
        if len(node_ids) == 1:
            return {node_ids[0]: (low + high) / 2}
        spacing = (high - low) / (len(node_ids) - 1)
        return {
            node_id: low + index * spacing
            for index, node_id in enumerate(node_ids)
        }
