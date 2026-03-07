# StreamLocal v2

Serveur de streaming LAN **sécurisé et chiffré** (HTTPS / TLS 1.2+).
Diffusez vos vidéos et photos sur votre réseau local depuis n'importe quel navigateur moderne, sans dépendance cloud.

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Démarrage](#démarrage)
- [Configuration](#configuration)
- [Certificat TLS](#certificat-tls)
- [Interface](#interface)
- [API v1](#api-v1)
- [Sécurité](#sécurité)
- [Structure du projet](#structure-du-projet)
- [Dépannage](#dépannage)

---

## Fonctionnalités

- Streaming vidéo avec **support HTTP Range** (seek, lecture progressive)
- Galerie photos avec **diaporama** et zoom
- **HTTPS / TLS 1.2+** — certificat auto-signé généré automatiquement
- Authentification par **code PIN** (haché SHA-256, protection brute-force)
- Interface web responsive, sans dépendance JavaScript externe
- API REST JSON complète (v1)
- Formats vidéo : MP4, MKV, AVI, MOV, WEBM, M4V, FLV, TS, M2TS
- Formats image : JPG, PNG, GIF, WEBP, BMP, TIFF, AVIF
- Raccourcis clavier (←/→, p/n, Espace)

---

## Prérequis

- Python **3.10+** (testé sur 3.13)
- `pip`

---

## Installation

```bash
# 1. Cloner / télécharger le projet
cd C:\Users\...\StreamLocal

# 2. Créer un environnement virtuel (recommandé)
python -m venv venv

# 3. L'activer
#    Windows :
venv\Scripts\activate
#    Linux / macOS :
source venv/bin/activate

# 4. Installer les dépendances
pip install -r requirements.txt
```

> **Pourquoi un venv ?** Windows dispose parfois de deux Python dans le PATH
> (`Python313\python.exe` + le stub `WindowsApps\python.exe`). Le venv
> garantit que le bon interpréteur est utilisé.

---

## Démarrage

```bash
# Activer le venv si ce n'est pas déjà fait
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# Lancer le serveur
python server.py
```

Au premier démarrage, le certificat TLS est généré automatiquement dans `certs/`.

Accès :

| Depuis | URL |
|--------|-----|
| La machine hôte | `https://localhost:8888` |
| Un autre appareil LAN | `https://<ip-de-la-machine>:8888` |

Le port et l'IP LAN sont affichés dans le terminal au démarrage.

---

## Configuration

Toute la configuration se trouve dans `config.ini` à la racine du projet.

```ini
[serveur]
host             = 0.0.0.0   ; Écouter sur toutes les interfaces réseau
port             = 8888       ; Port TCP (1024–65535)
session_minutes  = 0          ; Durée de session (0 = infinie)

[contenu]
repertoire       = .          ; Dossier racine des médias (chemin absolu ou relatif)
extensions_video = .mp4, .mkv, .avi, .mov, .webm, .m4v, .flv, .ts, .m2ts
extensions_image = .jpg, .jpeg, .png, .gif, .webp, .bmp, .tiff, .tif, .avif

[securite]
code_acces      = 135790      ; Code PIN d'accès (modifiez-le !)
max_tentatives  = 5           ; Tentatives avant blocage temporaire de l'IP
duree_blocage   = 30          ; Durée du blocage en secondes

[interface]
titre            = StreamLocal ; Titre affiché dans l'interface
diaporama_vitesse = 4          ; Vitesse du diaporama par défaut (secondes)
autoplay         = true        ; Passage automatique à la vidéo/photo suivante

[tls]
active = true                  ; false pour désactiver HTTPS (déconseillé)
cert   = certs/cert.pem        ; Chemin du certificat (relatif au projet)
cle    = certs/key.pem         ; Chemin de la clé privée
```

### Changer le dossier des médias

```ini
[contenu]
repertoire = D:\Films           ; Windows (chemin absolu)
; ou
repertoire = /mnt/nas/videos    ; Linux
; ou
repertoire = ../MesFichiers     ; Chemin relatif au dossier du projet
```

### Changer le code d'accès

```ini
[securite]
code_acces = MonNouveauCode
```

Redémarrez le serveur après toute modification de `config.ini`.

---

## Certificat TLS

Le certificat est auto-signé (RSA 2048 bits, valide 10 ans). Les navigateurs
afficheront un **avertissement de sécurité** la première fois — c'est normal
pour un usage réseau local privé.

### Accepter l'avertissement

- **Chrome / Edge** : cliquer sur "Paramètres avancés" → "Continuer vers le site"
- **Firefox** : "Avancé" → "Accepter le risque"
- **Safari** : "Afficher le certificat" → "Toujours faire confiance"

### Supprimer définitivement l'avertissement

Importez `certs/cert.pem` dans les certificats de confiance de votre OS :

**Windows :**
```
Gérer les certificats utilisateur → Autorités de certification racines de confiance → Importer → certs\cert.pem
```

**macOS :**
```bash
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain certs/cert.pem
```

**Android :** Paramètres → Sécurité → Installer un certificat → certs/cert.pem

### Régénérer le certificat

```bash
python generate_cert.py
```

Utile si l'IP LAN a changé ou si le certificat a expiré.

---

## Interface

### Mode Vidéo

- Cliquer sur un fichier dans la liste pour le lire
- Le lecteur supporte le **seek** (déplacement dans la timeline)
- **Auto-suivant** : passe automatiquement à la vidéo suivante en fin de lecture

### Mode Photo

- Cliquer sur une image pour l'afficher
- **Diaporama** : défilement automatique avec vitesse réglable (2s / 4s / 6s / 10s)
- **Zoom** : cliquer sur l'image pour zoomer / dézoomer
- **Boucle** : le diaporama repart au début en fin de galerie

### Raccourcis clavier

| Touche | Action |
|--------|--------|
| `←` ou `p` | Fichier précédent |
| `→` ou `n` | Fichier suivant |
| `Espace` | Lancer / arrêter le diaporama (mode photo) |

### Recherche

La barre de recherche filtre les fichiers en temps réel par nom.

---

## API v1

Toutes les routes API nécessitent une **session authentifiée**, sauf `/api/v1/auth` et `/login`.

### Authentification

```http
POST /api/v1/auth
Content-Type: application/json

{ "code": "votre_code" }
```

**Réponses :**

| Code HTTP | Corps | Signification |
|-----------|-------|---------------|
| `200` | `{ "ok": true }` | Authentifié |
| `401` | `{ "ok": false, "msg": "..." }` | Code incorrect |
| `429` | `{ "ok": false, "msg": "... Xs." }` | IP temporairement bloquée |

---

### Déconnexion

```http
GET /api/v1/logout
```

Détruit la session et redirige vers `/login`.

---

### Catalogue

```http
GET /api/v1/files/videos
GET /api/v1/files/photos
```

**Réponse :** tableau JSON

```json
[
  {
    "name": "film.mp4",
    "path": "sous-dossier/film.mp4",
    "ext":  "mp4",
    "size": "1.4 Go"
  }
]
```

---

### Stream vidéo

```http
GET /api/v1/stream/video/<path>
```

- Supporte l'en-tête `Range` (HTTP 206 Partial Content)
- Permet le **seek** depuis le navigateur ou un client externe

```bash
# Exemple avec curl
curl -H "Range: bytes=0-1023" https://localhost:8888/api/v1/stream/video/film.mp4 -k
```

---

### Servir une image

```http
GET /api/v1/stream/photo/<path>
```

---

### Métadonnées

```http
GET /api/v1/info/video/<path>
GET /api/v1/info/photo/<path>
```

**Réponse :**

```json
{
  "name": "film.mp4",
  "path": "sous-dossier/film.mp4",
  "ext":  "mp4",
  "size": "1.4 Go"
}
```

---

## Sécurité

| Mesure | Détail |
|--------|--------|
| **TLS 1.2+** | Tout le trafic est chiffré (HTTPS) |
| **Certificat RSA 2048** | Auto-signé, généré localement avec `cryptography` |
| **Code PIN haché** | SHA-256 — le code n'est jamais comparé en clair |
| **Protection brute-force** | Blocage IP configurable après N échecs |
| **Path traversal bloqué** | `resolve()` + `relative_to()` sur chaque requête fichier |
| **En-têtes HTTP sécurisés** | HSTS, X-Frame-Options, X-Content-Type-Options, X-XSS-Protection |
| **Session aléatoire** | Clé secrète de 32 octets régénérée à chaque démarrage |
| **Cache désactivé** | `Cache-Control: no-store` sur les flux média |

> **Note :** Ce serveur est conçu pour un **réseau local de confiance**.
> Ne l'exposez pas sur Internet sans mesures de sécurité supplémentaires
> (reverse proxy, authentification renforcée, pare-feu).

---

## Structure du projet

```
StreamLocal/
├── server.py               Point d'entrée — crée l'app Flask, lance le serveur
├── generate_cert.py        Générateur de certificat TLS auto-signé
├── config.ini              Configuration utilisateur
├── requirements.txt        Dépendances Python
│
├── core/
│   ├── config.py           Lit config.ini, expose toutes les constantes
│   ├── security.py         Auth, brute-force, décorateur @require_auth
│   └── files.py            Scan médias, taille lisible, détection IP LAN
│
├── api/
│   ├── __init__.py         register_blueprints(app)
│   ├── auth.py             /login  ·  POST /api/v1/auth  ·  GET /api/v1/logout
│   ├── stream.py           GET /api/v1/stream/video|photo/<path>
│   └── info.py             GET /api/v1/files/*  ·  GET /api/v1/info/*
│
├── templates/
│   ├── login.html          Page de connexion
│   └── index.html          Interface principale (lecteur + galerie)
│
└── certs/                  Créé automatiquement au premier démarrage
    ├── cert.pem            Certificat TLS (à importer sur vos appareils)
    └── key.pem             Clé privée (ne pas partager)
```

---

## Dépannage

### `ModuleNotFoundError: No module named 'flask'`

Windows a deux Python dans le PATH. Utilisez un environnement virtuel :

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

### Le navigateur affiche une erreur de certificat

C'est attendu pour un certificat auto-signé. Cliquez sur "Avancé" puis "Continuer".
Pour supprimer l'avertissement définitivement, importez `certs/cert.pem` dans
les certificats de confiance de votre système (voir section [Certificat TLS](#certificat-tls)).

### L'IP LAN affichée est incorrecte

Régénérez le certificat après avoir corrigé la configuration réseau :

```bash
python generate_cert.py
```

### Les fichiers ne s'affichent pas

Vérifiez que le `repertoire` dans `config.ini` pointe vers le bon dossier et
que les extensions sont bien listées dans `extensions_video` / `extensions_image`.

### Port déjà utilisé

Changez le port dans `config.ini` :

```ini
[serveur]
port = 9000
```

### Réinitialiser le certificat TLS

```bash
# Supprimer les anciens certificats
rm certs/cert.pem certs/key.pem   # Linux/macOS
del certs\cert.pem certs\key.pem  # Windows

# Régénérer (ou simplement relancer server.py)
python generate_cert.py
```
