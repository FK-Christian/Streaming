"""
StreamLocal — API Auth
─────────────────────────────────────────────
  GET  /login             → Page de connexion
  POST /api/v1/auth       → Authentification (JSON)
  GET  /api/v1/logout     → Déconnexion
"""
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from core.security import check_brute_force, record_failed, reset_attempts, verify_code
from core.config import SESSION_MIN

auth_bp = Blueprint("auth_bp", __name__)


@auth_bp.route("/login")
def login():
    """Affiche la page de connexion."""
    return render_template("login.html", error=None)


@auth_bp.route("/api/v1/auth", methods=["POST"])
def authenticate():
    """
    Authentifie l'utilisateur.

    Corps JSON : { "code": "xxxx" }
    Retour     : { "ok": true } | { "ok": false, "msg": "..." }
    Codes HTTP : 200 OK | 401 Unauthorized | 429 Too Many Requests
    """
    ip = request.remote_addr
    blocked, secs = check_brute_force(ip)
    if blocked:
        return jsonify({
            "ok": False,
            "msg": f"Trop de tentatives. Réessaie dans {secs}s."
        }), 429

    data = request.get_json(silent=True) or {}
    code = str(data.get("code", "")).strip()

    if verify_code(code):
        reset_attempts(ip)
        session["authed"] = True
        if SESSION_MIN > 0:
            session.permanent = True
        return jsonify({"ok": True}), 200

    record_failed(ip)
    return jsonify({"ok": False, "msg": "Code incorrect. Réessaie."}), 401


@auth_bp.route("/api/v1/logout")
def logout():
    """Détruit la session et redirige vers /login."""
    session.clear()
    return redirect(url_for("auth_bp.login"))
