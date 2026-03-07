"""
StreamLocal — Sécurité
Gestion de l'authentification, protection anti-brute-force,
hachage des codes d'accès, décorateur require_auth.
"""
import time
import hashlib
from functools import wraps
from flask import session, redirect, url_for

from core.config import ACCESS_CODE, MAX_ATTEMPTS, BLOCK_SECS

# ── État brute-force (en mémoire) ─────────────────────────────────────────────
_attempts: dict[str, list] = {}   # ip → [count, blocked_until]


def hash_code(code: str) -> str:
    """Hache un code d'accès avec SHA-256."""
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def verify_code(code: str) -> bool:
    """Compare le code fourni au code configuré (comparaison hachée)."""
    return hash_code(code.strip()) == hash_code(ACCESS_CODE)


def check_brute_force(ip: str) -> tuple[bool, int]:
    """Retourne (est_bloqué, secondes_restantes)."""
    now = time.time()
    rec = _attempts.get(ip, [0, 0])
    if rec[1] > now:
        return True, int(rec[1] - now)
    return False, 0


def record_failed(ip: str) -> None:
    """Enregistre une tentative échouée. Bloque l'IP si MAX_ATTEMPTS atteint."""
    now = time.time()
    rec = _attempts.get(ip, [0, 0])
    rec[0] += 1
    if rec[0] >= MAX_ATTEMPTS:
        rec[1] = now + BLOCK_SECS
        rec[0] = 0
    _attempts[ip] = rec


def reset_attempts(ip: str) -> None:
    """Réinitialise les tentatives pour une IP (après succès)."""
    _attempts.pop(ip, None)


def require_auth(f):
    """Décorateur : redirige vers /login si la session n'est pas authentifiée."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("authed"):
            return redirect(url_for("auth_bp.login"))
        return f(*args, **kwargs)
    return decorated
