"""
StreamLocal — Enregistrement des blueprints API
"""
from flask import Flask


def register_blueprints(app: Flask) -> None:
    from api.auth   import auth_bp
    from api.stream import stream_bp
    from api.info   import info_bp
    from api.upload import upload_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(stream_bp)
    app.register_blueprint(info_bp)
    app.register_blueprint(upload_bp)
