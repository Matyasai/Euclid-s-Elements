"""Serve the offline Euclid SVG frontend and proof JSON API."""

import argparse
import json
import math
import mimetypes
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from domain.catalog import PROPOSITIONS, build_elements_graph
from math_framework.geometry import Point

from .serializers import PARAMETER_SCHEMAS, serialize_graph, serialize_proof_steps


STATIC_DIR = Path(__file__).with_name("static").resolve()


class EuclidHandler(BaseHTTPRequestHandler):
    """Handle static assets and domain-backed proof requests."""

    server_version = "EuclidWeb/1.0"

    def do_GET(self) -> None:
        """Serve the graph API or a static file."""
        path = urlparse(self.path).path
        if path == "/api/graph":
            self._send_json(HTTPStatus.OK, serialize_graph(build_elements_graph()))
            return
        if path.startswith("/api/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown API route."})
            return
        self._serve_static(path)

    def do_POST(self) -> None:
        """Build a requested proposition from finite coordinate parameters."""
        path = urlparse(self.path).path
        prefix = "/api/proof/"
        if not path.startswith(prefix):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown API route."})
            return
        node_id = path[len(prefix):]
        if node_id not in PROPOSITIONS:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown proposition '{node_id}'."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or "{}")
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")
            points, choose_second = self._parse_parameters(node_id, payload)
            steps = PROPOSITIONS[node_id](*points, **choose_second)
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        self._send_json(HTTPStatus.OK, {"steps": serialize_proof_steps(steps)})

    def _parse_parameters(
        self, node_id: str, payload: dict[str, object]
    ) -> tuple[tuple[Point, ...], dict[str, bool]]:
        """Validate and convert coordinate fields for a proposition."""
        schema = PARAMETER_SCHEMAS[node_id]
        fields = schema["fields"]
        assert isinstance(fields, list)
        values: dict[str, float] = {}
        for field in fields:
            assert isinstance(field, dict)
            key = str(field["key"])
            if key not in payload:
                raise ValueError(f"Missing required field '{key}'.")
            try:
                value = float(payload[key])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Invalid number for '{key}'.") from error
            if not math.isfinite(value):
                raise ValueError(f"Field '{key}' must be finite.")
            values[key] = value
        points = tuple(
            Point(values[f"{letter.lower()}x"], values[f"{letter.lower()}y"])
            for letter in schema["points"]
        )
        choose_second = payload.get("choose_second", False)
        if not isinstance(choose_second, bool):
            raise ValueError("choose_second must be true or false.")
        kwargs = (
            {"choose_second": choose_second}
            if schema.get("choose_second")
            else {}
        )
        return points, kwargs

    def _serve_static(self, request_path: str) -> None:
        """Serve a contained static file with a safe MIME type."""
        relative = request_path.strip("/")
        if not relative:
            relative = "index.html"
        target = (STATIC_DIR / relative).resolve()
        try:
            target.relative_to(STATIC_DIR)
        except ValueError:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found."})
            return
        if not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found."})
            return
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(target.stat().st_size))
        self.end_headers()
        with target.open("rb") as handle:
            self.wfile.write(handle.read())

    def _send_json(self, status: HTTPStatus, payload: object) -> None:
        """Send a compact JSON response."""
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """Keep server logs concise."""
        super().log_message(format, *args)


def create_server(port: int) -> ThreadingHTTPServer:
    """Create the local HTTP server."""
    return ThreadingHTTPServer(("127.0.0.1", port), EuclidHandler)


def main() -> None:
    """Launch the local offline visualizer server."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    server = create_server(args.port)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Euclid visualizer running at {url}", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
