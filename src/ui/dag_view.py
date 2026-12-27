"""Scrollable dependency graph canvas with selectable, highlighted nodes."""

import tkinter as tk
from collections.abc import Callable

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
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.y_scroll.grid(row=0, column=1, sticky="ns")
        self.x_scroll.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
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
        """Draw connectors first, then node cards and their clickable labels."""
        self.canvas.delete("all")
        layers = self.graph.layers()
        card_width, card_height = 230, 82
        column_gap, row_gap = 74, 26
        left, top = 26, 26
        positions: dict[str, tuple[float, float]] = {}
        max_rows = max((len(layer) for layer in layers), default=0)

        for column, layer in enumerate(layers):
            for row, node in enumerate(layer):
                x = left + column * (card_width + column_gap)
                y = top + row * (card_height + row_gap)
                positions[node.id] = (x, y)

        for layer in layers:
            for node in layer:
                x, y = positions[node.id]
                for dependency_id in node.dependencies:
                    dep_x, dep_y = positions[dependency_id]
                    self.canvas.create_line(
                        dep_x + card_width,
                        dep_y + card_height / 2,
                        x,
                        y + card_height / 2,
                        fill="#B8C0CC",
                        width=1.5,
                        arrow=tk.LAST,
                        arrowshape=(9, 10, 4),
                        tags=("connector", f"edge:{dependency_id}:{node.id}"),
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
        total_height = max(
            top * 2,
            top + max_rows * (card_height + row_gap) - row_gap + top,
        )
        self.canvas.configure(scrollregion=(0, 0, total_width, total_height))