"""Flask application factory for Ledger drills."""
from __future__ import annotations

import os

from flask import Flask
from flask_wtf import CSRFProtect

csrf = CSRFProtect()


def create_app(config: dict | None = None) -> Flask:
    """Build the app. SECRET_KEY must come from the environment in production."""
    app = Flask(__name__)
    config = dict(config or {})

    secret = config.get("SECRET_KEY") or os.environ.get("SECRET_KEY")
    debug = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    if not secret:
        if debug or config.get("TESTING"):
            secret = "dev-only-not-secret"
        else:
            raise RuntimeError("SECRET_KEY environment variable is not set.")
    app.config["SECRET_KEY"] = secret
    app.config.update(config)

    csrf.init_app(app)

    from . import admin, auth, db, family, learner, teacher
    from .routes import bp
    db.init_app(app)
    app.register_blueprint(bp)
    for module in (auth, learner, family, teacher, admin):
        app.register_blueprint(module.bp)
    from .mock import bp as mock_bp
    app.register_blueprint(mock_bp)

    from ledgerdrills.curriculum import CAPS

    @app.context_processor
    def _caps():
        return {"caps": CAPS}

    @app.get("/healthz")
    def healthz():
        return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}

    return app
