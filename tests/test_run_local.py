"""The offline launcher keeps everything in one data folder and needs no key or service."""
import importlib
import re
import os

import run_local


def test_data_folder_secret_and_paths(tmp_path, monkeypatch):
    monkeypatch.setenv("LEDGER_DATA_DIR", str(tmp_path / "data"))
    for name in ("SECRET_KEY", "DATABASE_PATH", "TEMPLATES_DIR"):
        monkeypatch.delenv(name, raising=False)
    folder = run_local.configure()
    assert folder == tmp_path / "data" and (folder / "templates").is_dir()
    key = (folder / "secret_key").read_text()
    assert len(key) == 64 and os.environ["SECRET_KEY"] == key
    assert os.environ["DATABASE_PATH"] == str(folder / "ledger.db")
    # the same key comes back on the next start, so sign-ins survive restarts
    assert run_local.secret_key(folder) == key


def test_app_starts_with_no_ai_key_or_network_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("LEDGER_DATA_DIR", str(tmp_path))
    for name in ("SECRET_KEY", "DATABASE_PATH", "TEMPLATES_DIR", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    run_local.configure()
    app = importlib.import_module("app").create_app({"TESTING": True})
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/healthz").status_code == 200
    assert (tmp_path / "ledger.db").exists()


def test_pages_load_nothing_from_the_internet():
    root = os.path.join(os.path.dirname(__file__), "..", "app")
    for folder, _, files in os.walk(root):
        for name in files:
            if name.endswith((".html", ".css", ".js")):
                text = open(os.path.join(folder, name), encoding="utf-8").read()
                # links the reader may click (the licence credit) are fine; loaded assets are not
                assert not re.search(r'(src=|<link[^>]*href=|url\()["\']?https?://', text), name


def test_default_port_avoids_airplay(monkeypatch):
    """Port 5000 is taken by AirPlay Receiver on Macs, so the default is 5050."""
    seen = {}

    class FakeApp:
        def run(self, **kw):
            seen.update(kw)

    monkeypatch.setattr(run_local, "configure", lambda: "data")
    monkeypatch.setattr(importlib.import_module("app"), "create_app", lambda: FakeApp())
    run_local.main(["--no-browser"])
    assert seen["port"] == 5050 and seen["host"] == "127.0.0.1"
