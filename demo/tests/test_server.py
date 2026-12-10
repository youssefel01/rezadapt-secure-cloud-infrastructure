import io
import json
import subprocess
import unittest
from unittest.mock import patch

from src import server


class MemoryConnection:
    def __init__(self, request):
        self.input = io.BytesIO(request)
        self.output = bytearray()

    def makefile(self, mode, *args):
        if mode == "rb":
            return self.input
        raise ValueError(mode)

    def sendall(self, data):
        self.output.extend(data)


def request(path, method="GET"):
    connection = MemoryConnection(
        f"{method} {path} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".encode()
    )
    server.DemoHandler(connection, ("127.0.0.1", 8080), None)
    headers, body = bytes(connection.output).split(b"\r\n\r\n", 1)
    return int(headers.split()[1]), headers.lower(), body


class DemoTests(unittest.TestCase):
    def test_home_and_head(self):
        status, headers, body = request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"text/html", headers)
        self.assertIn(b"Cloud Infrastructure Demo", body)
        self.assertEqual(request("/", method="HEAD")[2], b"")

    def test_health_is_independent_of_database(self):
        with patch.dict(server.os.environ, {"PGHOST": "db"}), patch.object(
            server.subprocess, "run"
        ) as runner:
            status, _, body = request("/healthz")
        self.assertEqual((status, json.loads(body)), (200, {"status": "ok"}))
        runner.assert_not_called()

    def test_unknown_path(self):
        self.assertEqual(request("/absent")[0], 404)

    def test_ready_without_database(self):
        with patch.dict(server.os.environ, {"PGHOST": ""}):
            status, _, body = request("/readyz")
        self.assertEqual((status, json.loads(body)["database"]), (200, "disabled"))

    def test_ready_runs_fixed_read_only_query(self):
        with patch.dict(server.os.environ, {"PGHOST": "db"}), patch.object(
            server.subprocess,
            "run",
            return_value=subprocess.CompletedProcess([], 0, stdout=b"1\n"),
        ) as runner:
            status, _, body = request("/readyz")
        self.assertEqual((status, json.loads(body)["database"]), (200, "available"))
        args, kwargs = runner.call_args
        self.assertEqual(args[0][-2:], ["-c", "SELECT 1"])
        self.assertIn("default_transaction_read_only=on", kwargs["env"]["PGOPTIONS"])
        self.assertEqual(kwargs["timeout"], 4)

    def test_database_errors_return_generic_503(self):
        errors = (
            OSError("example diagnostic"),
            subprocess.TimeoutExpired("psql", 4),
            subprocess.CompletedProcess([], 1, stdout=b"example diagnostic"),
        )
        for error in errors:
            with self.subTest(error_type=type(error)), patch.dict(
                server.os.environ, {"PGHOST": "db"}
            ), patch.object(server.subprocess, "run") as runner:
                if isinstance(error, Exception):
                    runner.side_effect = error
                else:
                    runner.return_value = error
                status, _, body = request("/readyz")
                self.assertEqual(status, 503)
                self.assertEqual(json.loads(body)["database"], "unavailable")
                self.assertNotIn(b"example diagnostic", body)
