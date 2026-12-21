"""The Werkzeug debugger must never be served, even on the loopback bind:
`tailscale serve` proxies the tailnet to 127.0.0.1
(debug-guard-ineffective-under-tailscale-loopback-proxy)."""
import runpy
import sys
from pathlib import Path

import werkzeug.serving

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

import db  # noqa: E402


def test_hiking_debug_on_loopback_does_not_serve_the_werkzeug_debugger(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    monkeypatch.setenv("HIKING_DEBUG", "1")
    monkeypatch.setenv("HIKING_HOST", "127.0.0.1")
    served = {}
    monkeypatch.setattr(werkzeug.serving, "run_simple", lambda host, port, app, **kw: served.update(kw))

    runpy.run_path(str(BACKEND / "app.py"), run_name="__main__")

    assert served["use_debugger"] is False
