import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import deliver as d


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "tstack"
        for names in d.SOURCES.values():
            for name in names:
                p = self.root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("marker " + name)
        cfg = self.root.parent / "tstack-runtime/config/models.json"
        cfg.parent.mkdir(parents=True)
        cfg.write_text(json.dumps(dict.fromkeys(d.ROLES, "fixture")))
        (self.root / "agents/unrelated.md").write_text("private-test-marker")

    def test_exact_context(self):
        for role in d.ROLES:
            m = d.build(role, "brief", self.root)["messages"]
            self.assertEqual(m[1], {"role": "user", "content": "brief"})
            system = m[0]["content"]
            self.assertTrue(system.startswith("marker agents/" + role + ".md"))
            self.assertEqual("core/orchestration.md" in system, role == "local-supervisor")
            for other in d.SOURCES:
                self.assertEqual("agents/"+other+".md" in system, other == role)
            for text in ["private-test-marker", "AGENTS.md"]:
                self.assertNotIn(text, system)

    def test_primary(self):
        self.assertIn("marker AGENTS.md", d.instructions("primary-supervisor", self.root))
        with self.assertRaises(ValueError):
            d.build("primary-supervisor", "brief", self.root)

    def test_reloads_and_forgets(self):
        d.build("worker", "old-task", self.root)
        (self.root / "agents/worker.md").write_text("updated")
        msg = d.build("worker", "new", self.root)["messages"]
        self.assertIn("updated", msg[0]["content"])
        self.assertNotIn("old-task", str(msg))

    def test_rejects_bad_inputs(self):
        for role, brief in [("../escape","x"), ("worker"," "), ("worker","é"*3100)]:
            with self.assertRaises(ValueError):
                d.build(role, brief, self.root)
        p = self.root / "agents/worker.md"
        p.rename(p.with_suffix(".bak"))
        with self.assertRaises(ValueError):
            d.build("worker", "b", self.root)
        p.symlink_to(self.root / "agents/unrelated.md")
        with self.assertRaises(ValueError):
            d.build("worker", "b", self.root)

    @patch.dict("os.environ", {"CODEX_NETWORK_PROXY_ACTIVE":"1","http_proxy":"http://127.0.0.1:32101"}, clear=True)
    @patch("deliver.http.client.HTTPConnection")
    @patch('deliver.check_workspace')
    def test_closed_on_error(self, guard, connection):
        response = connection.return_value.getresponse.return_value
        for status, model, reason in [(302,"fixture","stop"),(200,"other","stop"),(200,"fixture","length")]:
            response.status = status
            response.read.return_value = json.dumps(dict(model=model,done=True,done_reason=reason))
            with self.assertRaises(ValueError):
                d.deliver("reviewer", "brief", self.root)
        self.assertEqual(connection.call_count, 3)

    @patch("deliver.http.client.HTTPConnection")
    def test_fail_closed(self, connection):
        for url in ("", "http://localhost:9999", "http://example.com:123", "http://127.0.0.1:11434",
                    "http://127.0.0.1:99999", "http://127.0.0.1:3210/path"):
            with patch.dict("os.environ", {"CODEX_NETWORK_PROXY_ACTIVE":"1","http_proxy":url}, clear=True):
                with self.assertRaises(ValueError):
                    d.ollama()
        with patch.dict("os.environ", {"HTTP_PROXY":"http://127.0.0.1:32101"}, clear=True):
            with self.assertRaises(ValueError):
                d.ollama()
        connection.assert_not_called()

    @patch.dict("os.environ", {"CODEX_NETWORK_PROXY_ACTIVE":"1","HTTP_PROXY":"http://127.0.0.1:32101",
                               "NO_PROXY":"*"}, clear=True)
    @patch("deliver.http.client.HTTPConnection")
    def test_fixed_routes(self, connection):
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"models":[]}'
        d.ollama()
        conn.request.assert_called_once_with("GET","http://127.0.0.1:11434/api/tags")
        response.status = 403
        with self.assertRaises(ValueError):
            d.ollama({"text":"https://example.org"})
        self.assertEqual(conn.request.call_args.args[:2], ("POST","http://127.0.0.1:11434/api/chat"))
        self.assertEqual(connection.call_count, 2)
        connection.assert_called_with("127.0.0.1",32101,timeout=120)
        self.assertEqual(conn.close.call_count, 2)

    @patch("deliver.http.client.HTTPConnection")
    def test_missing_proxy_diagnostic(self, connection):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ValueError, "marker absent, HTTP proxy absent"):
                d.check()
        with patch.dict("os.environ", {"HTTP_PROXY": "http://secret.invalid"}, clear=True):
            with self.assertRaises(ValueError) as error:
                d.check()
            self.assertIn("HTTP proxy present", str(error.exception))
            self.assertNotIn("secret", str(error.exception))
        connection.assert_not_called()

    @patch.dict("os.environ", {"CODEX_NETWORK_PROXY_ACTIVE":"1","HTTP_PROXY":"http://127.0.0.1:32101"}, clear=True)
    @patch("deliver.http.client.HTTPConnection")
    def test_workspace_guard(self, connection):
        base = self.root.parent
        protected = [base / ".codex/config.toml", self.root / ".git/config",
                     base / "tstack-personal/.git/config"]
        for path in protected:
            path.parent.mkdir(parents=True)
            path.touch()
        protected.append(base / "tstack-runtime/config/models.json")
        logs = base / "tstack-runtime/logs"
        logs.mkdir()
        with patch("deliver.os.access", side_effect=lambda p, mode: p == logs):
            d.check_workspace(self.root)
        for writable in protected:
            with patch("deliver.os.access", side_effect=lambda p, mode: p in (logs, writable)):
                with self.assertRaisesRegex(ValueError, "writable"):
                    d.check(self.root)
                with self.assertRaisesRegex(ValueError, "writable"):
                    d.deliver("worker", "test", self.root)
        with patch("deliver.os.access", return_value=False):
            with self.assertRaisesRegex(ValueError, "logs"):
                d.check(self.root)
        connection.assert_not_called()
