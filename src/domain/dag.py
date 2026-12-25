from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum


class NodeKind(Enum):
    """Classify the role of a node in Euclid's Elements."""

    DEFINITION = "definition"
    POSTULATE = "postulate"
    COMMON_NOTION = "common_notion"
    PROPOSITION = "proposition"


@dataclass(frozen=True)
class ElementNode:
    """Represent an immutable item in the dependency graph.

    Uses unique IDs (such as 'POST.1' or 'PROP.I.1') to link each item
    to its declared prerequisite IDs.
    """

    id: str
    title: str
    kind: NodeKind
    statement: str
    dependencies: tuple[str, ...] = ()


class DependencyGraph:
    """Store and validate directed dependencies between Elements items."""

    def __init__(self, nodes: Sequence[ElementNode]) -> None:
        """Build a validated DAG and compute longest-path topological layers.

        Raises ValueError on duplicate node IDs, duplicate or unknown
        dependencies, or cycles.
        """
        nodes_by_id: dict[str, ElementNode] = {}
        for node in nodes:
            if node.id in nodes_by_id:
                raise ValueError(f"Duplicate node ID: '{node.id}'.")
            nodes_by_id[node.id] = node

        dependents: dict[str, list[str]] = {
            node_id: [] for node_id in nodes_by_id
        }
        in_degree: dict[str, int] = {}

        for node in nodes_by_id.values():
            if len(set(node.dependencies)) != len(node.dependencies):
                raise ValueError(f"Duplicate dependency in node '{node.id}'.")
            for dep_id in node.dependencies:
                if dep_id not in nodes_by_id:
                    raise ValueError(
                        f"Node '{node.id}' depends on unknown node '{dep_id}'."
                    )
                dependents[dep_id].append(node.id)
            in_degree[node.id] = len(node.dependencies)

        levels: dict[str, int] = {}
        queue = deque(
            node_id for node_id, degree in in_degree.items() if degree == 0
        )
        for node_id in queue:
            levels[node_id] = 0

        processed = 0
        while queue:
            current_id = queue.popleft()
            processed += 1
            for child_id in dependents[current_id]:
                levels[child_id] = max(
                    levels.get(child_id, 0),
                    levels[current_id] + 1,
                )
                in_degree[child_id] -= 1
                if in_degree[child_id] == 0:
                    queue.append(child_id)

        if processed != len(nodes_by_id):
            raise ValueError("Dependency graph contains a cycle.")

        self.__nodes = nodes_by_id
        self.__dependents = {k: tuple(v) for k, v in dependents.items()}
        self.__levels = levels

    def get_node(self, node_id: str) -> ElementNode:
        """Return the node matching the given ID.

        Raises KeyError if no node exists with that ID.
        """
        if node_id not in self.__nodes:
            raise KeyError(f"Unknown node ID: '{node_id}'.")
        return self.__nodes[node_id]

    def dependencies_of(self, node_id: str) -> tuple[ElementNode, ...]:
        """Return the direct prerequisite nodes in declared order.

        Raises KeyError if the node ID is unknown.
        """
        node = self.get_node(node_id)
        return tuple(self.__nodes[dep_id] for dep_id in node.dependencies)

    def dependents_of(self, node_id: str) -> tuple[ElementNode, ...]:
        """Return the nodes that directly depend on the given node.

        Raises KeyError if the node ID is unknown.
        """
        self.get_node(node_id)
        return tuple(
            self.__nodes[child_id] for child_id in self.__dependents[node_id]
        )

    def level_of(self, node_id: str) -> int:
        """Return the zero-based topological layer index (0 for roots).

        Raises KeyError if the node ID is unknown.
        """
        self.get_node(node_id)
        return self.__levels[node_id]

    def layers(self) -> list[tuple[ElementNode, ...]]:
        """Group nodes into topological layers from roots upward.

        Returns an empty list if the graph contains no nodes.
        """
        if not self.__levels:
            return []
        max_level = max(self.__levels.values())
        grouped: list[list[ElementNode]] = [[] for _ in range(max_level + 1)]
        for node in self.__nodes.values():
            grouped[self.__levels[node.id]].append(node)
        return [tuple(layer) for layer in grouped]
