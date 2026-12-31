"""Main desktop application for exploring Euclid's Elements."""

import math
import tkinter as tk
from tkinter import ttk

from domain.catalog import PROPOSITIONS, build_elements_graph
from domain.dag import ElementNode, NodeKind
from domain.propositions import ProofStep
from math_framework.geometry import Point

from .canvas_view import ProofCanvas
from .dag_view import NODE_COLORS, DagView

PROPOSITION_INPUT_FIELDS: dict[
    str, tuple[tuple[str, str, str], ...]
] = {
    "PROP.I.1": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "1"),
        ("by", "B · y", "0"),
    ),
    "PROP.I.2": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "2"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "2"),
        ("cy", "C · y", "1"),
    ),
    "PROP.I.3": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "4"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "0"),
        ("cy", "C · y", "2"),
        ("dx", "D · x", "1.5"),
        ("dy", "D · y", "2"),
    ),
    "PROP.I.4": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "3"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "1"),
        ("cy", "C · y", "2"),
        ("dx", "D · x", "6"),
        ("dy", "D · y", "0"),
        ("ex", "E · x", "6"),
        ("ey", "E · y", "3"),
        ("fx", "F · x", "4"),
        ("fy", "F · y", "1"),
    ),
    "PROP.I.5": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "3"),
        ("bx", "B · x", "-2"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "2"),
        ("cy", "C · y", "0"),
    ),
    "PROP.I.6": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "3"),
        ("bx", "B · x", "-2"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "2"),
        ("cy", "C · y", "0"),
    ),
    "PROP.I.7": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "4"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "1.5"),
        ("cy", "C · y", "2.5"),
    ),
    "PROP.I.8": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "3"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "1"),
        ("cy", "C · y", "2"),
        ("dx", "D · x", "6"),
        ("dy", "D · y", "0"),
        ("ex", "E · x", "6"),
        ("ey", "E · y", "3"),
        ("fx", "F · x", "4"),
        ("fy", "F · y", "1"),
    ),
    "PROP.I.9": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "3"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "1"),
        ("cy", "C · y", "2"),
    ),
    "PROP.I.10": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "4"),
        ("by", "B · y", "0"),
    ),
    "PROP.I.11": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "4"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "2"),
        ("cy", "C · y", "0"),
    ),
    "PROP.I.12": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "0"),
        ("bx", "B · x", "4"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "2"),
        ("cy", "C · y", "2"),
    ),
    "PROP.I.13": (
        ("ax", "A · x", "0"),
        ("ay", "A · y", "2"),
        ("bx", "B · x", "2"),
        ("by", "B · y", "0"),
        ("cx", "C · x", "0"),
        ("cy", "C · y", "0"),
        ("dx", "D · x", "4"),
        ("dy", "D · y", "0"),
    ),
}
PROPOSITION_POINT_LABELS: dict[str, tuple[str, ...]] = {
    "PROP.I.1": ("A", "B", "C", "D", "G", "L"),
    "PROP.I.2": ("A", "B", "C", "D", "G", "L"),
    "PROP.I.3": ("A", "B", "C", "D", "L", "E"),
    "PROP.I.4": ("A", "B", "C", "D", "E", "F"),
    "PROP.I.5": ("A", "B", "C", "F", "G"),
    "PROP.I.6": ("A", "B", "C", "D"),
    "PROP.I.7": ("A", "B", "C", "D"),
    "PROP.I.8": ("A", "B", "C", "D", "E", "F"),
    "PROP.I.9": ("A", "B", "C", "D", "E", "F"),
    "PROP.I.10": ("A", "B", "C", "D"),
    "PROP.I.11": ("A", "B", "C", "D", "E", "F"),
    "PROP.I.12": ("A", "B", "C", "D", "E", "G", "H"),
    "PROP.I.13": ("A", "B", "C", "D", "E"),
}


class ElementsApp:
    """Manage the application window and coordinate graph/detail views."""

    def __init__(self, root: tk.Tk) -> None:
        """Build the themed application shell and select Proposition I.1."""
        self.root = root
        self.graph = build_elements_graph()
        self.selected_node: ElementNode | None = None
        self.steps: list[ProofStep] = []
        self.proof_points: tuple[Point, ...] = ()
        self.current_step = 0
        self.playback_job: str | None = None
        self.playback_delay_ms = 900
        self.root.title("Euclid's Elements — Book I Visualizer")
        self.root.geometry("1600x900")
        self.root.minsize(1100, 700)
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", self._leave_fullscreen)
        self.root.bind("<F11>", self._toggle_fullscreen)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._configure_style()
        self._build_shell()
        self.dag_view.select("PROP.I.1", notify=False)
        self._show_node(self.graph.get_node("PROP.I.1"))

    def _leave_fullscreen(self, _event: tk.Event) -> None:
        """Exit fullscreen when Escape is pressed."""
        self.root.attributes("-fullscreen", False)

    def _toggle_fullscreen(self, _event: tk.Event) -> None:
        """Toggle fullscreen mode when F11 is pressed."""
        fullscreen = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not fullscreen)

    def _configure_style(self) -> None:
        """Apply the calm slate-and-blue application theme."""
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", background="#F5F6F8", foreground="#1F2937")
        style.configure("TFrame", background="#F5F6F8")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("Header.TFrame", background="#FFFFFF")
        style.configure(
            "TLabel", background="#F5F6F8", foreground="#1F2937"
        )
        style.configure("Card.TLabel", background="#FFFFFF")
        style.configure("Muted.TLabel", foreground="#667085")
        style.configure(
            "Title.TLabel",
            background="#FFFFFF",
            foreground="#1F2937",
            font=("TkDefaultFont", 16, "bold"),
        )
        style.configure(
            "Section.TLabel",
            background="#FFFFFF",
            foreground="#1F2937",
            font=("TkDefaultFont", 12, "bold"),
        )
        style.configure(
            "Badge.TLabel",
            background="#DBEAFE",
            foreground="#1D4ED8",
            padding=(8, 3),
            font=("TkDefaultFont", 9, "bold"),
        )
        style.configure(
            "TButton", padding=(10, 6), background="#FFFFFF"
        )
        style.map(
            "Accent.TButton",
            background=[("!disabled", "#2563EB"), ("disabled", "#B6C7E7")],
            foreground=[("!disabled", "#FFFFFF"), ("disabled", "#FFFFFF")],
        )
        style.configure("Accent.TButton", padding=(11, 6))
        style.configure("TEntry", padding=5, fieldbackground="#FFFFFF")
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor="#E7EBF0",
            background="#2563EB",
        )

    def _build_shell(self) -> None:
        """Create the header, resizable panes, and status footer."""
        self.root.configure(background="#F5F6F8")
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)

        header = ttk.Frame(self.root, style="Header.TFrame", padding=(24, 16))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            header,
            text="Euclid's Elements",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Book I · Explore the dependencies and construction steps",
            style="Muted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))

        self.panes = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.panes.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        self.left_pane = ttk.Frame(
            self.panes, style="Card.TFrame", padding=14
        )
        self.right_pane = ttk.Frame(
            self.panes, style="Card.TFrame", padding=0
        )
        self.panes.add(self.left_pane, weight=1)
        self.panes.add(self.right_pane, weight=2)
        self._build_graph_panel()
        self._build_detail_scroller()

        footer = ttk.Frame(self.root, style="Header.TFrame", padding=(18, 8))
        footer.grid(row=2, column=0, sticky="ew")
        self.status_var = tk.StringVar(
            value="Select an Elements item to inspect its dependencies."
        )
        ttk.Label(
            footer, textvariable=self.status_var, style="Muted.TLabel"
        ).pack(anchor="w")

    def _build_graph_panel(self) -> None:
        """Place the node-kind legend and scrollable graph canvas."""
        self.left_pane.rowconfigure(2, weight=1)
        self.left_pane.columnconfigure(0, weight=1)
        ttk.Label(
            self.left_pane,
            text="Dependency graph",
            style="Section.TLabel",
        ).grid(row=0, column=0, sticky="w")
        legend = ttk.Frame(self.left_pane, style="Card.TFrame")
        legend.grid(row=1, column=0, sticky="ew", pady=(10, 12))
        legend_items = (
            (NodeKind.DEFINITION, "Definition"),
            (NodeKind.POSTULATE, "Postulate"),
            (NodeKind.COMMON_NOTION, "Common notion"),
            (NodeKind.PROPOSITION, "Proposition"),
        )
        for column, (kind, label) in enumerate(legend_items):
            item = ttk.Frame(legend, style="Card.TFrame")
            item.grid(row=0, column=column, sticky="w", padx=(0, 10))
            tk.Label(
                item,
                width=2,
                background=NODE_COLORS[kind],
                relief="solid",
                borderwidth=1,
            ).pack(side=tk.LEFT, padx=(0, 4))
            ttk.Label(
                item, text=label, style="Muted.TLabel"
            ).pack(side=tk.LEFT)

        self.dag_view = DagView(
            self.left_pane,
            self.graph,
            self._show_node,
        )
        self.dag_view.grid(row=2, column=0, sticky="nsew")

    def _build_detail_scroller(self) -> None:
        """Create a vertically scrollable host for node and proof details."""
        self.right_pane.rowconfigure(0, weight=1)
        self.right_pane.columnconfigure(0, weight=1)
        self.detail_canvas = tk.Canvas(
            self.right_pane,
            background="#FFFFFF",
            highlightthickness=0,
        )
        scrollbar = ttk.Scrollbar(
            self.right_pane,
            orient="vertical",
            command=self.detail_canvas.yview,
        )
        self.detail_canvas.configure(yscrollcommand=scrollbar.set)
        self.detail_canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.detail_content = ttk.Frame(
            self.detail_canvas, style="Card.TFrame", padding=22
        )
        self.detail_window = self.detail_canvas.create_window(
            (0, 0), window=self.detail_content, anchor="nw"
        )
        self.detail_content.bind(
            "<Configure>", self._update_detail_scrollregion
        )
        self.detail_canvas.bind(
            "<Configure>", self._resize_detail_content
        )
        self.detail_canvas.bind("<MouseWheel>", self._on_detail_mousewheel)
        self.detail_canvas.bind("<Button-4>", self._on_detail_mousewheel)
        self.detail_canvas.bind("<Button-5>", self._on_detail_mousewheel)

    def _update_detail_scrollregion(self, _event: tk.Event) -> None:
        """Keep the detail panel scroll region sized to its contents."""
        self.detail_canvas.configure(
            scrollregion=self.detail_canvas.bbox("all")
        )

    def _resize_detail_content(self, event: tk.Event) -> None:
        """Keep detail content fitted to the available panel width."""
        self.detail_canvas.itemconfigure(
            self.detail_window, width=max(event.width, 1)
        )

    def _on_detail_mousewheel(self, event: tk.Event) -> str:
        """Scroll detail content for Windows, macOS, and Linux wheels."""
        if getattr(event, "num", None) == 4:
            self.detail_canvas.yview_scroll(-3, "units")
        elif getattr(event, "num", None) == 5:
            self.detail_canvas.yview_scroll(3, "units")
        else:
            delta = int(getattr(event, "delta", 0))
            if delta:
                self.detail_canvas.yview_scroll(-1 if delta > 0 else 1, "units")
        return "break"

    def _show_node(self, node: ElementNode) -> None:
        """Render node metadata, related-item links, and its proof controls."""
        self._cancel_playback()
        self.selected_node = node
        for child in self.detail_content.winfo_children():
            child.destroy()

        heading = ttk.Frame(self.detail_content, style="Card.TFrame")
        heading.pack(fill=tk.X)
        ttk.Label(
            heading, text=node.title, style="Section.TLabel"
        ).pack(side=tk.LEFT)
        ttk.Label(
            heading, text=node.kind.value.replace("_", " ").title(),
            style="Badge.TLabel",
        ).pack(side=tk.RIGHT)
        ttk.Label(
            self.detail_content,
            text=node.statement,
            style="Card.TLabel",
            wraplength=620,
            justify=tk.LEFT,
        ).pack(fill=tk.X, anchor="w", pady=(12, 16))
        self._add_relationships(node)

        builder = PROPOSITIONS.get(node.id)
        if builder is None:
            self.steps = []
            self.proof_points = ()
            self.current_step = 0
            ttk.Separator(self.detail_content).pack(fill=tk.X, pady=14)
            ttk.Label(
                self.detail_content,
                text="Interactive construction is not available for this item yet.",
                style="Muted.TLabel",
                wraplength=620,
            ).pack(fill=tk.X, anchor="w")
            self.status_var.set(f"Selected {node.id} · {node.kind.value}.")
            return

        self._build_proof_controls(node)
        self.apply_inputs()
        self.status_var.set(f"Selected {node.id} · interactive construction.")

    def _add_relationships(self, node: ElementNode) -> None:
        """Show direct prerequisite and dependent nodes as jump links."""
        for title, nodes in (
            ("Uses", self.graph.dependencies_of(node.id)),
            ("Used by", self.graph.dependents_of(node.id)),
        ):
            section = ttk.Frame(self.detail_content, style="Card.TFrame")
            section.pack(fill=tk.X, anchor="w", pady=(0, 8))
            ttk.Label(
                section, text=f"{title}  ", style="Muted.TLabel"
            ).pack(side=tk.LEFT, anchor="n")
            links = ttk.Frame(section, style="Card.TFrame")
            links.pack(side=tk.LEFT, fill=tk.X, expand=True)
            if nodes:
                for related in nodes:
                    ttk.Button(
                        links,
                        text=related.id,
                        command=lambda node_id=related.id: self.dag_view.select(
                            node_id
                        ),
                    ).pack(side=tk.LEFT, padx=(0, 5), pady=(0, 3))
            else:
                ttk.Label(
                    links, text="None", style="Muted.TLabel"
                ).pack(side=tk.LEFT)

    def _build_proof_controls(self, node: ElementNode) -> None:
        """Create proposition inputs, drawing surface, and playback controls."""
        ttk.Separator(self.detail_content).pack(fill=tk.X, pady=(8, 14))
        ttk.Label(
            self.detail_content,
            text="Construction",
            style="Section.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        inputs = ttk.Frame(self.detail_content, style="Card.TFrame")
        inputs.pack(fill=tk.X, pady=(0, 6))
        self.input_vars = {
            field[0]: tk.StringVar(value=field[2])
            for field in PROPOSITION_INPUT_FIELDS[node.id]
        }
        input_fields = PROPOSITION_INPUT_FIELDS[node.id]
        group_count = self._build_point_inputs(inputs, input_fields)
        self.choose_second = tk.BooleanVar(value=False)
        controls = ttk.Frame(inputs, style="Card.TFrame")
        controls.grid(
            row=1,
            column=0,
            columnspan=group_count,
            sticky="ew",
            pady=(8, 0),
        )
        controls.columnconfigure(0, weight=1)
        if node.id not in {
            "PROP.I.4",
            "PROP.I.5",
            "PROP.I.6",
            "PROP.I.7",
            "PROP.I.8",
            "PROP.I.9",
            "PROP.I.10",
            "PROP.I.11",
            "PROP.I.12",
            "PROP.I.13",
        }:
            ttk.Checkbutton(
                controls,
                text="Choose the other intersection",
                variable=self.choose_second,
            ).pack(side=tk.LEFT)
        ttk.Button(
            controls,
            text="Apply",
            style="Accent.TButton",
            command=self.apply_inputs,
        ).pack(side=tk.RIGHT)

        self.input_error_var = tk.StringVar(value="")
        ttk.Label(
            self.detail_content,
            textvariable=self.input_error_var,
            foreground="#B42318",
            background="#FFFFFF",
            wraplength=620,
        ).pack(anchor="w", pady=(2, 8))

        self.proof_canvas = ProofCanvas(
            self.detail_content, height=350
        )
        self.proof_canvas.pack(fill=tk.BOTH, expand=True, pady=(4, 12))
        self.step_var = tk.StringVar(value="Step 0 / 0")
        self.description_var = tk.StringVar(value="")
        self.justification_var = tk.StringVar(value="")
        ttk.Label(
            self.detail_content,
            textvariable=self.step_var,
            style="Muted.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            self.detail_content,
            textvariable=self.description_var,
            style="Card.TLabel",
            wraplength=620,
            justify=tk.LEFT,
        ).pack(fill=tk.X, anchor="w", pady=(5, 3))
        ttk.Label(
            self.detail_content,
            textvariable=self.justification_var,
            style="Badge.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        controls = ttk.Frame(self.detail_content, style="Card.TFrame")
        controls.pack(fill=tk.X, pady=(0, 4))
        self.prev_button = ttk.Button(
            controls, text="Prev", command=self.previous_step
        )
        self.prev_button.pack(side=tk.LEFT, padx=(0, 6))
        self.next_button = ttk.Button(
            controls, text="Next", command=self.next_step
        )
        self.next_button.pack(side=tk.LEFT, padx=(0, 6))
        self.play_button = ttk.Button(
            controls, text="Play", command=self.toggle_playback
        )
        self.play_button.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            controls, text="Reset", command=self.reset_steps
        ).pack(side=tk.LEFT)

    def _build_point_inputs(
        self,
        parent: ttk.Frame,
        fields: tuple[tuple[str, str, str], ...],
    ) -> int:
        """Group point coordinates into compact, balanced side-by-side panels."""
        letters = tuple(dict.fromkeys(field[0][0] for field in fields))
        split_at = (len(letters) + 1) // 2 if len(letters) > 3 else len(letters)
        groups = [letters[:split_at]]
        if split_at < len(letters):
            groups.append(letters[split_at:])

        for column, group_letters in enumerate(groups):
            heading = "".join(letter.upper() for letter in group_letters)
            group = ttk.Frame(parent, style="Card.TFrame", padding=(4, 2))
            group.grid(row=0, column=column, sticky="nsew", padx=(0, 8))
            parent.columnconfigure(column, weight=1)
            ttk.Label(
                group, text=heading, style="Section.TLabel"
            ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 3))
            for axis, column_index in (("x", 1), ("y", 2)):
                ttk.Label(
                    group, text=axis, style="Muted.TLabel"
                ).grid(row=1, column=column_index, sticky="w")
            for row, letter in enumerate(group_letters, start=2):
                ttk.Label(
                    group, text=letter.upper(), style="Muted.TLabel"
                ).grid(row=row, column=0, sticky="w", padx=(0, 5))
                for axis, column_index in (("x", 1), ("y", 2)):
                    ttk.Entry(
                        group,
                        textvariable=self.input_vars[f"{letter}{axis}"],
                        width=7,
                    ).grid(
                        row=row,
                        column=column_index,
                        sticky="ew",
                        padx=(0, 6),
                    )
        return len(groups)

    def apply_inputs(self) -> None:
        """Validate point coordinates and rebuild the selected proposition."""
        self._cancel_playback()
        node = self.selected_node
        if node is None or node.id not in PROPOSITIONS:
            return
        values: dict[str, float] = {}
        for key, variable in self.input_vars.items():
            try:
                value = float(variable.get())
            except ValueError:
                self._set_input_error(
                    f"Enter a valid number for {key[0].upper()} ({key[1]})."
                )
                return
            if not math.isfinite(value):
                self._set_input_error(
                    f"{key[0].upper()} ({key[1]}) must be a finite number."
                )
                return
            values[key] = value
        try:
            point_letters = tuple(dict.fromkeys(key[0] for key in values))
            points = tuple(
                Point(values[f"{letter}x"], values[f"{letter}y"])
                for letter in point_letters
            )
            if node.id in {
                "PROP.I.4",
                "PROP.I.5",
                "PROP.I.6",
                "PROP.I.7",
                "PROP.I.8",
                "PROP.I.9",
                "PROP.I.10",
                "PROP.I.11",
                "PROP.I.12",
                "PROP.I.13",
            }:
                self.steps = PROPOSITIONS[node.id](*points)
            else:
                self.steps = PROPOSITIONS[node.id](
                    *points,
                    choose_second=self.choose_second.get(),
                )
        except ValueError as error:
            self._set_input_error(str(error))
            return

        self.proof_points = points
        self.input_error_var.set("")
        self.current_step = 1 if self.steps else 0
        self._update_step_display()

    def _set_input_error(self, message: str) -> None:
        """Clear any stale construction and show an inline validation message."""
        self.steps = []
        self.proof_points = ()
        self.current_step = 0
        self.input_error_var.set(message)
        self._update_step_display()

    def _update_step_display(self) -> None:
        """Refresh canvas, step text, and navigation button availability."""
        total = len(self.steps)
        self.step_var.set(
            f"Step {self.current_step} / {total}" if total else "Step 0 / 0"
        )
        if self.current_step:
            step = self.steps[self.current_step - 1]
            self.description_var.set(step.description)
            self.justification_var.set(step.justification)
        else:
            self.description_var.set("")
            self.justification_var.set("")
        self.proof_canvas.set_proof(
            self.steps,
            self.current_step,
            self.proof_points,
            PROPOSITION_POINT_LABELS[self.selected_node.id],
        )
        self.prev_button.configure(
            state=tk.NORMAL if self.current_step > 1 else tk.DISABLED
        )
        self.next_button.configure(
            state=tk.NORMAL
            if self.current_step < total
            else tk.DISABLED
        )
        self.play_button.configure(
            text="Pause" if self.playback_job is not None else "Play",
            state=tk.NORMAL if total > 1 else tk.DISABLED,
        )

    def previous_step(self) -> None:
        """Move back one construction step and stop any playback."""
        self._cancel_playback()
        if self.current_step > 1:
            self.current_step -= 1
            self._update_step_display()

    def next_step(self) -> None:
        """Move forward one construction step and stop any playback."""
        self._cancel_playback()
        if self.current_step < len(self.steps):
            self.current_step += 1
            self._update_step_display()

    def reset_steps(self) -> None:
        """Return the construction display to its first step."""
        self._cancel_playback()
        self.current_step = 1 if self.steps else 0
        self._update_step_display()

    def toggle_playback(self) -> None:
        """Start timed playback or cancel its pending callback."""
        if self.playback_job is not None:
            self._cancel_playback()
            self._update_step_display()
            return
        if not self.steps or self.current_step >= len(self.steps):
            return
        self.playback_job = self.root.after(
            self.playback_delay_ms, self._advance_playback
        )
        self._update_step_display()

    def _advance_playback(self) -> None:
        """Advance one step and schedule the next frame when needed."""
        self.playback_job = None
        if self.current_step < len(self.steps):
            self.current_step += 1
            self._update_step_display()
        if self.current_step < len(self.steps):
            self.playback_job = self.root.after(
                self.playback_delay_ms, self._advance_playback
            )
            self.play_button.configure(text="Pause")
        else:
            self.play_button.configure(text="Play")

    def _cancel_playback(self) -> None:
        """Cancel the stored animation callback if one is pending."""
        if self.playback_job is not None:
            self.root.after_cancel(self.playback_job)
            self.playback_job = None

    def close(self) -> None:
        """Stop animation callbacks before closing the root window."""
        self._cancel_playback()
        self.root.destroy()


def main() -> None:
    """Launch the Euclid's Elements desktop visualizer."""
    root = tk.Tk()
    ElementsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()