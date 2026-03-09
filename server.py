#!/usr/bin/env python3
# ── Garantit que le dossier du projet est dans sys.path (Windows + Linux) ────
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
# ─────────────────────────────────────────────────────────────────────────────
"""
╔══════════════════════════════════════════════════════════╗
║          📡 StreamLocal v2 — Serveur LAN HTTPS           ║
╠══════════════════════════════════════════════════════════╣
║  Lance   : python server.py                              ║
║  Config  : config.ini                                    ║
║  Accès   : https://<ip-lan>:<port>                       ║
╠══════════════════════════════════════════════════════════╣
║  API v1 disponible :                                     ║
║  POST  /api/v1/auth                 Authentification     ║
║  GET   /api/v1/logout               Déconnexion          ║
║  GET   /api/v1/files/videos         Catalogue vidéos     ║
║  GET   /api/v1/files/photos         Catalogue photos     ║
║  GET   /api/v1/stream/video/<path>  Stream vidéo (HTTPS) ║
║  GET   /api/v1/stream/photo/<path>  Servir image         ║
║  GET   /api/v1/info/video/<path>    Métadonnées vidéo    ║
║  GET   /api/v1/info/photo/<path>    Métadonnées photo    ║
║  POST  /api/v1/upload/video         Upload vidéo         ║
║  POST  /api/v1/upload/photo         Upload photo         ║
╚══════════════════════════════════════════════════════════╝
"""
import secrets
import ssl
from flask import Flask, render_template

from core.config   import (HOST, PORT, SESSION_MIN, VIDEO_DIR,
                            SITE_TITLE, SLIDE_SPEED, AUTOPLAY,
                            TLS_ACTIVE, TLS_CERT, TLS_KEY,
                            UPLOAD_VIDEO_DIR, UPLOAD_PHOTO_DIR)
from core.security import require_auth
from core.files    import get_videos, get_photos, get_local_ip
from api           import register_blueprints

# ── Application Flask ─────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

if SESSION_MIN > 0:
    from datetime import timedelta
    app.permanent_session_lifetime = timedelta(minutes=SESSION_MIN)

# ── En-têtes de sécurité sur toutes les réponses ──────────────────────────────
@app.after_request
def add_security_headers(resp):
    resp.headers["X-Frame-Options"]        = "DENY"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-XSS-Protection"]       = "1; mode=block"
    resp.headers["Referrer-Policy"]        = "same-origin"
    if TLS_ACTIVE:
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return resp

# ── Blueprints API ────────────────────────────────────────────────────────────
register_blueprints(app)

# ── Route principale ──────────────────────────────────────────────────────────
@app.route("/")
@require_auth
def index():
    files    = get_videos()
    photos   = get_photos()
    local_ip = get_local_ip()

    rel_files  = [f.relative_to(VIDEO_DIR).as_posix() for f in files]
    rel_photos = [p.relative_to(VIDEO_DIR).as_posix() for p in photos]
    protocol   = "https" if TLS_ACTIVE else "http"

    return render_template(
        "index.html",
        files      = list(zip(files, rel_files)),
        photos     = list(zip(photos, rel_photos)),
        video_dir  = str(VIDEO_DIR),
        host       = local_ip,
        port       = PORT,
        site_title = SITE_TITLE,
        slide_speed= SLIDE_SPEED * 1000,
        autoplay   = "true" if AUTOPLAY else "false",
        protocol   = protocol,
    )


# ── Démarrage ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    local_ip = get_local_ip()
    protocol = "https" if TLS_ACTIVE else "http"

    print(f"\n{'═' * 56}")
    print(f"  📡  {SITE_TITLE} v2 — Serveur LAN Sécurisé")
    print(f"{'═' * 56}")

    # ── TLS setup ──────────────────────────────────────────────────
    ssl_ctx = None
    if TLS_ACTIVE:
        if not TLS_CERT.exists() or not TLS_KEY.exists():
            print(f"  🔑  Génération du certificat TLS auto-signé…")
            from generate_cert import generate_self_signed_cert
            generate_self_signed_cert(TLS_CERT, TLS_KEY, extra_ips=[local_ip])

        ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ssl_ctx.load_cert_chain(TLS_CERT, TLS_KEY)
        print(f"  🔒  TLS      : activé  (TLS 1.2 minimum)")
        print(f"  📜  Cert     : {TLS_CERT.relative_to(TLS_CERT.parent.parent)}")
    else:
        print(f"  ⚠   TLS      : désactivé (HTTP non chiffré)")

    print(f"  📁  Dossier  : {VIDEO_DIR}")
    print(f"  📤  Upload V : {UPLOAD_VIDEO_DIR}")
    print(f"  📤  Upload P : {UPLOAD_PHOTO_DIR}")
    print(f"  🌐  Local    : {protocol}://localhost:{PORT}")
    print(f"  📱  LAN      : {protocol}://{local_ip}:{PORT}")
    print(f"  ⏱   Session  : {'infinie' if SESSION_MIN == 0 else f'{SESSION_MIN} min'}")
    print(f"{'═' * 56}")
    print(f"  ◈   API v1 :")
    print(f"  ├─ POST  /api/v1/auth")
    print(f"  ├─ GET   /api/v1/logout")
    print(f"  ├─ GET   /api/v1/files/videos")
    print(f"  ├─ GET   /api/v1/files/photos")
    print(f"  ├─ GET   /api/v1/stream/video/<path>")
    print(f"  ├─ GET   /api/v1/stream/photo/<path>")
    print(f"  ├─ GET   /api/v1/info/video/<path>")
    print(f"  ├─ GET   /api/v1/info/photo/<path>")
    print(f"  ├─ POST  /api/v1/upload/video")
    print(f"  └─ POST  /api/v1/upload/photo")
    print(f"{'═' * 56}\n")

    # ── Scan initial ────────────────────────────────────────────────
    videos = get_videos()
    photos = get_photos()
    print(f"  ▶   {len(videos)} vidéo(s)  |  🖼  {len(photos)} photo(s)")
    print(f"{'═' * 56}\n")

    app.run(host=HOST, port=PORT, threaded=True, ssl_context=ssl_ctx)
