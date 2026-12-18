# -*- coding: utf-8 -*-
"""Outil du VENDEUR (ne pas distribuer, ne pas mettre la clé privée sur GitHub).

  python tools/make_license.py init                  -> crée la paire de clés (une seule fois)
  python tools/make_license.py issue client@mail.com -> génère une clé de licence à envoyer
"""
import base64
import datetime
import json
import os
import re
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE_FILE = os.path.join(HERE, "private_key.txt")
LICENSING = os.path.join(os.path.dirname(HERE), "licensing.py")
PREFIX = "JD1-"


def b64(data):
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def b64d(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def init():
    if os.path.exists(PRIVATE_FILE):
        sys.exit("private_key.txt existe déjà : ne l'écrasez pas, vos anciennes clés deviendraient invalides.")
    private = Ed25519PrivateKey.generate()
    raw_private = private.private_bytes(serialization.Encoding.Raw,
                                        serialization.PrivateFormat.Raw,
                                        serialization.NoEncryption())
    raw_public = private.public_key().public_bytes(serialization.Encoding.Raw,
                                                   serialization.PublicFormat.Raw)
    with open(PRIVATE_FILE, "w", encoding="utf-8") as f:
        f.write(b64(raw_private))
    with open(LICENSING, encoding="utf-8") as f:
        code = f.read()
    code, n = re.subn(r'^PUBLIC_KEY_B64 = ".*"$', f'PUBLIC_KEY_B64 = "{b64(raw_public)}"',
                      code, flags=re.M)
    if n != 1:
        sys.exit("Ligne PUBLIC_KEY_B64 introuvable dans licensing.py")
    with open(LICENSING, "w", encoding="utf-8") as f:
        f.write(code)
    print("OK. Clé privée : tools/private_key.txt  (SAUVEGARDEZ-LA, ne la publiez JAMAIS)")
    print("Clé publique écrite dans licensing.py -> recompilez l'application.")


def issue(email):
    if not os.path.exists(PRIVATE_FILE):
        sys.exit("Lancez d'abord :  python tools/make_license.py init")
    with open(PRIVATE_FILE, encoding="utf-8") as f:
        private = Ed25519PrivateKey.from_private_bytes(b64d(f.read().strip()))
    payload = {"v": 1, "p": "pro", "e": email,
               "i": datetime.date.today().isoformat()}
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    print(PREFIX + b64(body) + "." + b64(private.sign(body)))


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "init":
        init()
    elif len(sys.argv) == 3 and sys.argv[1] == "issue":
        issue(sys.argv[2])
    else:
        print(__doc__)
