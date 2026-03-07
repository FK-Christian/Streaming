"""
StreamLocal — API Stream
─────────────────────────────────────────────────────────────────────
  GET /api/v1/stream/video/<path:filename>   → Stream vidéo chiffré
                                               Supporte HTTP Range
                                               (lecture progressive)
  GET /api/v1/stream/photo/<path:filename>   → Servir une image
─────────────────────────────────────────────────────────────────────
Tout le trafic est chiffré TLS (HTTPS). L'identité du client est
vérifiée via session Flask avant chaque requête de flux.
"""
import re
import mimetypes
from flask import Blueprint, abort, send_file, request, Response

from core.config import VIDEO_DIR, VIDEO_EXTS, IMAGE_EXTS
from core.security import require_auth

stream_bp = Blueprint("stream_bp", __name__)

# Taille de chunk pour le streaming (64 Ko)
_CHUNK = 65_536

# En-têtes de sécurité communs à tous les flux
_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Cache-Control":          "no-store",
}


@stream_bp.route("/api/v1/stream/video/<path:filename>")
@require_auth
def stream_video(filename: str):
    """
    Diffuse un fichier vidéo via HTTPS avec support du protocole Range.

    - Accès : authentification de session obligatoire
    - Chiffrement : TLS (géré par le contexte SSL du serveur)
    - Range : le client peut demander n'importe quel segment (seek)
    - Path traversal : bloqué par résolution + vérification relative_to()
    """
    path = (VIDEO_DIR / filename).resolve()
    try:
        path.relative_to(VIDEO_DIR)
    except ValueError:
        abort(403)

    if not path.exists() or path.suffix.lower() not in VIDEO_EXTS:
        abort(404)

    file_size = path.stat().st_size
    mime      = mimetypes.guess_type(str(path))[0] or "video/mp4"
    range_hdr = request.headers.get("Range")

    if range_hdr:
        # ── Partial content (HTTP 206) ─────────────────────────────
        m = re.search(r"bytes=(\d+)-(\d*)", range_hdr)
        if not m:
            abort(416)
        start = int(m.group(1))
        end   = int(m.group(2)) if m.group(2) else file_size - 1
        end   = min(end, file_size - 1)
        length = end - start + 1

        def generate():
            with open(path, "rb") as fh:
                fh.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = fh.read(min(_CHUNK, remaining))
                    if not chunk:
                        break
                    remaining -= len(chunk)
                    yield chunk

        headers = {
            **_SECURITY_HEADERS,
            "Content-Range":  f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges":  "bytes",
            "Content-Length": str(length),
            "Content-Type":   mime,
        }
        return Response(generate(), 206, headers=headers)

    # ── Contenu complet (HTTP 200) ─────────────────────────────────
    return send_file(path, mimetype=mime)


@stream_bp.route("/api/v1/stream/photo/<path:filename>")
@require_auth
def serve_photo(filename: str):
    """
    Sert une image via HTTPS.

    - Accès : authentification de session obligatoire
    - Path traversal : bloqué
    """
    path = (VIDEO_DIR / filename).resolve()
    try:
        path.relative_to(VIDEO_DIR)
    except ValueError:
        abort(403)

    if not path.exists() or path.suffix.lower() not in IMAGE_EXTS:
        abort(404)

    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return send_file(path, mimetype=mime)
