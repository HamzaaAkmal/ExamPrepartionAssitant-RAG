from flask import Flask, send_from_directory

from app.config import Config
from app.routes.api import api_bp


def create_app() -> Flask:
    Config.ensure_directories()

    app = Flask(
        __name__,
        static_folder=str(Config.FRONTEND_DIR),
        static_url_path="",
    )
    app.config.from_object(Config)

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    # Keep routing simple for a static single-page frontend.
    @app.get("/<path:path>")
    def static_proxy(path: str):
        target = Config.FRONTEND_DIR / path
        if target.exists() and target.is_file():
            return send_from_directory(app.static_folder, path)
        return send_from_directory(app.static_folder, "index.html")

    app.register_blueprint(api_bp)
    return app
