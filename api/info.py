"""
StreamLocal — API Info & Catalogue
──────────────────────────────────────────────────────────────────────
  GET /api/v1/files/videos               → Liste JSON des vidéos
  GET /api/v1/files/photos               → Liste JSON des photos
  GET /api/v1/info/video/<path:filename> → Métadonnées d'une vidéo
  GET /api/v1/info/photo/<path:filename> → Métadonnées d'une photo
──────────────────────────────────────────────────────────────────────
Tous les endpoints retournent du JSON et exigent une session valide.
"""
from flask import Blueprint, abort, jsonify

from core.config import VIDEO_DIR
from core.security import require_auth
from core.files import get_videos, get_photos, human_size

info_bp = Blueprint("info_bp", __name__)


def _file_dict(f):
    """Sérialise un Path en dict JSON."""
    return {
        "name": f.name,
        "path": f.relative_to(VIDEO_DIR).as_posix(),
        "ext":  f.suffix.lower().lstrip("."),
        "size": human_size(f),
    }


@info_bp.route("/api/v1/files/videos")
@require_auth
def list_videos():
    """
    Retourne le catalogue complet des vidéos disponibles.

    Réponse : [{ name, path, ext, size }, ...]
    """
    return jsonify([_file_dict(f) for f in get_videos()])


@info_bp.route("/api/v1/files/photos")
@require_auth
def list_photos():
    """
    Retourne le catalogue complet des photos disponibles.

    Réponse : [{ name, path, ext, size }, ...]
    """
    return jsonify([_file_dict(p) for p in get_photos()])


@info_bp.route("/api/v1/info/video/<path:filename>")
@require_auth
def video_info(filename: str):
    """
    Retourne les métadonnées d'un fichier vidéo.

    Réponse : { name, size, ext }
    """
    path = (VIDEO_DIR / filename).resolve()
    try:
        path.relative_to(VIDEO_DIR)
    except ValueError:
        abort(403)
    if not path.exists():
        return jsonify({"size": "?", "name": filename, "ext": "?"})
    return jsonify(_file_dict(path))


@info_bp.route("/api/v1/info/photo/<path:filename>")
@require_auth
def photo_info(filename: str):
    """
    Retourne les métadonnées d'une photo.

    Réponse : { name, size, ext }
    """
    path = (VIDEO_DIR / filename).resolve()
    try:
        path.relative_to(VIDEO_DIR)
    except ValueError:
        abort(403)
    if not path.exists():
        return jsonify({"size": "?", "name": filename, "ext": "?"})
    return jsonify(_file_dict(path))
