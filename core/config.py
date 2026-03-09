"""
StreamLocal — Configuration centralisée
Lit config.ini et expose toutes les constantes de l'application.
"""
import configparser
from pathlib import Path

SCRIPT_DIR  = Path(__file__).resolve().parent.parent
CONFIG_FILE = SCRIPT_DIR / "config.ini"

cfg = configparser.ConfigParser()
cfg.read_dict({
    "serveur":   {"host": "0.0.0.0", "port": "8888", "session_minutes": "0"},
    "contenu":   {
        "repertoire":           ".",
        "extensions_video":     ".mp4, .mkv, .avi, .mov, .webm, .m4v, .flv, .ts, .m2ts",
        "extensions_image":     ".jpg, .jpeg, .png, .gif, .webp, .bmp, .tiff, .tif, .avif",
        "dossier_upload_video": "uploads/videos",
        "dossier_upload_photo": "uploads/photos",
    },
    "securite":  {"code_acces": "1234", "max_tentatives": "5", "duree_blocage": "30"},
    "interface": {"titre": "StreamLocal", "diaporama_vitesse": "4", "autoplay": "true"},
    "tls":       {"active": "true", "cert": "certs/cert.pem", "cle": "certs/key.pem"},
})

if CONFIG_FILE.exists():
    cfg.read(CONFIG_FILE, encoding="utf-8")
else:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        cfg.write(f)
    print(f"  ℹ  config.ini créé dans {SCRIPT_DIR}")

# ── Serveur ───────────────────────────────────────────────────────────────────
HOST        = cfg["serveur"]["host"]
PORT        = int(cfg["serveur"]["port"])
SESSION_MIN = int(cfg["serveur"]["session_minutes"])

# ── Contenu ───────────────────────────────────────────────────────────────────
VIDEO_DIR = Path(cfg["contenu"]["repertoire"]).expanduser()
if not VIDEO_DIR.is_absolute():
    VIDEO_DIR = (SCRIPT_DIR / VIDEO_DIR).resolve()
else:
    VIDEO_DIR = VIDEO_DIR.resolve()

VIDEO_EXTS = {e.strip() for e in cfg["contenu"]["extensions_video"].split(",")}
IMAGE_EXTS = {e.strip() for e in cfg["contenu"]["extensions_image"].split(",")}


def _resolve_upload_dir(raw: str) -> Path:
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = (SCRIPT_DIR / p).resolve()
    else:
        p = p.resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


UPLOAD_VIDEO_DIR = _resolve_upload_dir(cfg["contenu"]["dossier_upload_video"])
UPLOAD_PHOTO_DIR = _resolve_upload_dir(cfg["contenu"]["dossier_upload_photo"])

# ── Sécurité ──────────────────────────────────────────────────────────────────
ACCESS_CODE  = cfg["securite"]["code_acces"]
MAX_ATTEMPTS = int(cfg["securite"]["max_tentatives"])
BLOCK_SECS   = int(cfg["securite"]["duree_blocage"])

# ── Interface ─────────────────────────────────────────────────────────────────
SITE_TITLE  = cfg["interface"]["titre"]
SLIDE_SPEED = int(cfg["interface"]["diaporama_vitesse"])
AUTOPLAY    = cfg["interface"]["autoplay"].lower() == "true"

# ── TLS ───────────────────────────────────────────────────────────────────────
TLS_ACTIVE = cfg["tls"]["active"].lower() == "true"
TLS_CERT   = SCRIPT_DIR / cfg["tls"]["cert"]
TLS_KEY    = SCRIPT_DIR / cfg["tls"]["cle"]
