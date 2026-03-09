"""
StreamLocal — API Upload
─────────────────────────────────────────────────────────────────────
  POST /api/v1/upload/video   → Enregistre une vidéo dans UPLOAD_VIDEO_DIR
  POST /api/v1/upload/photo   → Enregistre une image dans UPLOAD_PHOTO_DIR
─────────────────────────────────────────────────────────────────────
Sécurité :
  - Authentification de session obligatoire
  - Extension vérifiée dans la liste blanche config
  - Nom de fichier assaini (werkzeug secure_filename)
  - Pas de dépassement de dossier possible
"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from core.config import VIDEO_EXTS, IMAGE_EXTS, UPLOAD_VIDEO_DIR, UPLOAD_PHOTO_DIR
from core.security import require_auth

upload_bp = Blueprint("upload_bp", __name__)

# Taille max par défaut : 4 Go pour vidéo, 100 Mo pour photo
_MAX_VIDEO_BYTES = 4 * 1024 * 1024 * 1024
_MAX_PHOTO_BYTES = 100 * 1024 * 1024


def _save_file(file_storage, allowed_exts, dest_dir, max_bytes):
    """Valide et enregistre un fichier uploadé. Retourne (path, error_msg)."""
    if not file_storage or file_storage.filename == "":
        return None, "Aucun fichier reçu"

    original = secure_filename(file_storage.filename)
    if not original:
        return None, "Nom de fichier invalide"

    ext = "." + original.rsplit(".", 1)[-1].lower() if "." in original else ""
    if ext not in allowed_exts:
        return None, f"Extension non autorisée : {ext}"

    dest = dest_dir / original
    # Évite l'écrasement silencieux : ajoute un suffixe si le fichier existe
    if dest.exists():
        stem, suffix = original.rsplit(".", 1) if "." in original else (original, "")
        counter = 1
        while dest.exists():
            name = f"{stem}_{counter}.{suffix}" if suffix else f"{stem}_{counter}"
            dest = dest_dir / name
            counter += 1

    # Lecture en streaming pour limiter la mémoire
    written = 0
    with open(dest, "wb") as fh:
        while True:
            chunk = file_storage.stream.read(65_536)
            if not chunk:
                break
            written += len(chunk)
            if written > max_bytes:
                fh.close()
                dest.unlink(missing_ok=True)
                return None, "Fichier trop volumineux"
            fh.write(chunk)

    return dest, None


@upload_bp.route("/api/v1/upload/video", methods=["POST"])
@require_auth
def upload_video():
    """Upload d'une vidéo vers UPLOAD_VIDEO_DIR."""
    file = request.files.get("file")
    path, err = _save_file(file, VIDEO_EXTS, UPLOAD_VIDEO_DIR, _MAX_VIDEO_BYTES)
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"ok": True, "filename": path.name, "dest": str(UPLOAD_VIDEO_DIR)}), 200


@upload_bp.route("/api/v1/upload/photo", methods=["POST"])
@require_auth
def upload_photo():
    """Upload d'une photo vers UPLOAD_PHOTO_DIR."""
    file = request.files.get("file")
    path, err = _save_file(file, IMAGE_EXTS, UPLOAD_PHOTO_DIR, _MAX_PHOTO_BYTES)
    if err:
        return jsonify({"error": err}), 400
    return jsonify({"ok": True, "filename": path.name, "dest": str(UPLOAD_PHOTO_DIR)}), 200
