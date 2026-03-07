#!/usr/bin/env python3
"""
StreamLocal — Générateur de certificat TLS auto-signé
Usage : python generate_cert.py

Génère un certificat RSA 2048 bits valide 10 ans pour localhost
et l'IP LAN courante. Utilisé automatiquement au démarrage si
aucun certificat n'est présent dans certs/.

Dépendance : pip install cryptography
"""
import datetime
import ipaddress
from pathlib import Path


def generate_self_signed_cert(
    cert_path: Path,
    key_path:  Path,
    days:      int = 3650,
    extra_ips: list[str] | None = None,
) -> bool:
    """
    Génère une paire clé/certificat TLS auto-signé.

    Args:
        cert_path : chemin de sortie pour le certificat (.pem)
        key_path  : chemin de sortie pour la clé privée (.pem)
        days      : durée de validité en jours (défaut 10 ans)
        extra_ips : liste d'adresses IP supplémentaires à inclure dans le SAN

    Returns:
        True si succès, False sinon.
    """
    try:
        from cryptography                                 import x509
        from cryptography.x509.oid                       import NameOID
        from cryptography.hazmat.primitives              import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric   import rsa
    except ImportError:
        print("  ⚠  Bibliothèque manquante : pip install cryptography")
        return False

    # ── Génération de la clé RSA 2048 ────────────────────────────────────────
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME,         "StreamLocal"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME,   "StreamLocal LAN"),
        x509.NameAttribute(NameOID.COUNTRY_NAME,        "FR"),
    ])

    # ── Subject Alternative Names ─────────────────────────────────────────────
    san_entries = [
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
    ]
    for ip_str in (extra_ips or []):
        try:
            san_entries.append(x509.IPAddress(ipaddress.IPv4Address(ip_str)))
        except ValueError:
            pass

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=days))
        .add_extension(x509.SubjectAlternativeName(san_entries), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )

    # ── Écriture sur disque ───────────────────────────────────────────────────
    cert_path.parent.mkdir(parents=True, exist_ok=True)

    with open(key_path, "wb") as fh:
        fh.write(key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        ))
    key_path.chmod(0o600)   # lecture seule pour le propriétaire

    with open(cert_path, "wb") as fh:
        fh.write(cert.public_bytes(serialization.Encoding.PEM))

    print(f"  ✅  Certificat : {cert_path}")
    print(f"  ✅  Clé privée : {key_path}")
    print(f"  ℹ   Validité   : {days} jours ({days//365} ans)")
    return True


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from core.config  import TLS_CERT, TLS_KEY
    from core.files   import get_local_ip

    local_ip = get_local_ip()
    print(f"\n  🔐  Génération du certificat TLS pour StreamLocal")
    print(f"  IP LAN détectée : {local_ip}\n")
    ok = generate_self_signed_cert(TLS_CERT, TLS_KEY, extra_ips=[local_ip])
    if ok:
        print("\n  ℹ   Ajoutez ce certificat à vos appareils pour éviter l'avertissement HTTPS.")
        print(f"  📄  Chemin : {TLS_CERT}\n")
