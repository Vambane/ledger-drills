"""Run Ledger drills on this computer, with no internet and no paid service.

Everything the app saves (accounts, classes, attempts, teacher templates and the
secret key that signs sign-ins) lives in one folder, ``data/`` next to this file,
so it survives restarts and can be backed up by copying that folder.

    python run_local.py            # this computer only, opens the browser
    python run_local.py --lan      # also reachable by other devices on the same Wi-Fi
    python run_local.py --port 8080 --no-browser

Set LEDGER_DATA_DIR to keep the data folder somewhere else.
"""
from __future__ import annotations

import argparse
import os
import secrets
import socket
import threading
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent


def data_dir() -> Path:
    path = Path(os.environ.get("LEDGER_DATA_DIR") or HERE / "data")
    (path / "templates").mkdir(parents=True, exist_ok=True)
    return path


def secret_key(folder: Path) -> str:
    """Read the saved key, or make one on first run so sign-ins survive restarts."""
    key_file = folder / "secret_key"
    if key_file.exists() and key_file.read_text().strip():
        return key_file.read_text().strip()
    key = secrets.token_hex(32)
    key_file.write_text(key)
    try:
        key_file.chmod(0o600)
    except OSError:  # Windows ignores Unix permissions
        pass
    return key


def lan_address() -> str | None:
    """This computer's address on the local network (no data is sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return None


def configure() -> Path:
    folder = data_dir()
    os.environ.setdefault("SECRET_KEY", secret_key(folder))
    os.environ.setdefault("DATABASE_PATH", str(folder / "ledger.db"))
    os.environ.setdefault("TEMPLATES_DIR", str(folder / "templates"))
    return folder


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run Ledger drills on this computer.")
    parser.add_argument("--lan", action="store_true",
                        help="let other devices on the same network use this computer as the server")
    parser.add_argument("--port", type=int, default=5050,
                        help="port to use (5000 is taken by AirPlay Receiver on Macs)")
    parser.add_argument("--no-browser", action="store_true", help="don't open the browser")
    args = parser.parse_args(argv)

    folder = configure()
    from app import create_app  # after the environment is set

    app = create_app()
    host = "0.0.0.0" if args.lan else "127.0.0.1"
    local_url = f"http://localhost:{args.port}/"
    print(f"\nLedger drills is running. Open {local_url}")
    if args.lan:
        ip = lan_address()
        print(f"Learners on the same Wi-Fi can open http://{ip or 'THIS-COMPUTER-IP'}:{args.port}/")
    print(f"Data is saved in {folder}")
    print("Close this window (or press Ctrl+C) to stop.\n")
    if not args.no_browser:
        threading.Timer(1.5, webbrowser.open, args=(local_url,)).start()
    app.run(host=host, port=args.port, debug=False, threaded=True, use_reloader=False)


if __name__ == "__main__":
    main()
