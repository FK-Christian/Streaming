"""
StreamLocal — Utilitaires fichiers
Scan des vidéos/photos, calcul de taille, récupération IP locale.
"""
import socket
from pathlib import Path

from core.config import VIDEO_DIR, VIDEO_EXTS, IMAGE_EXTS


def get_videos() -> list[Path]:
    """Retourne toutes les vidéos triées par dossier puis par nom."""
    results = []
    for f in VIDEO_DIR.rglob("*"):
        try:
            if f.is_file() and f.suffix.lower() in VIDEO_EXTS:
                results.append(f)
        except OSError:
            pass
    return sorted(results, key=lambda x: (x.parent, x.name.lower()))


def get_photos() -> list[Path]:
    """Retourne toutes les photos triées par dossier puis par nom."""
    results = []
    for f in VIDEO_DIR.rglob("*"):
        try:
            if f.is_file() and f.suffix.lower() in IMAGE_EXTS:
                results.append(f)
        except OSError:
            pass
    return sorted(results, key=lambda x: (x.parent, x.name.lower()))


def human_size(path: Path) -> str:
    """Retourne la taille d'un fichier en format lisible (Ko, Mo, Go)."""
    try:
        size = path.stat().st_size
    except OSError:
        return "? o"
    unit = "o"
    for u in ["o", "Ko", "Mo", "Go"]:
        unit = u
        if size < 1024:
            break
        size /= 1024
    return f"{size:.1f} {unit}"


def get_local_ip() -> str:
    """Retourne l'IP LAN de la machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"
