# -*- coding: utf-8 -*-
"""
Johnson Download — core/security.py
Sécurité des URL et intégrité des fichiers.
- validate_url : anti-SSRF (schémas, IP privées/locales), renvoie l'URL nettoyée
- sha256_file  : empreinte SHA-256 d'un fichier (streaming, fichiers volumineux OK)
"""
from __future__ import annotations

import hashlib
import ipaddress
import socket
from urllib.parse import urlparse

BLOCKED_SCHEMES = ("file:", "ftp:", "gopher:", "ldap:", "dict:", "jar:")


class SecurityError(ValueError):
    """URL refusée par la politique de sécurité."""


def _resolve_host(hostname: str) -> list[str]:
    """Résout un nom d'hôte en adresses IP (peut lever socket.gaierror)."""
    try:
        return [info[4][0] for info in socket.getaddrinfo(hostname, None)]
    except socket.gaierror:
        return []


def validate_url(url: str) -> str:
    """
    Valide une URL avant tout téléchargement.

    Règles (cahier des charges §9) :
    - schémas autorisés : http / https uniquement (jamais TLS désactivé)
    - refus des URL sans nom d'hôte
    - refus des destinations privées/locales (anti-SSRF) :
        localhost, 127.0.0.0/8, 10/8, 172.16/12, 192.168/16, 169.254/16,
        IPv6 link-local/unique-local, métadonnées cloud (169.254.169.254)
    Lève SecurityError si refusée ; renvoie l'URL sinon.
    """
    if not url or not isinstance(url, str):
        raise SecurityError("URL vide.")
    url = url.strip()
    low = url.lower()
    for bad in BLOCKED_SCHEMES:
        if low.startswith(bad):
            raise SecurityError(f"Schéma interdit : {bad}")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise SecurityError("Seuls http et https sont autorisés.")
    host = parsed.hostname
    if not host:
        raise SecurityError("URL sans nom d'hôte.")

    # IP littérale dans le nom d'hôte ?
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise SecurityError(f"Adresse privée/locale interdite : {host}")
    except ValueError:
        pass  # ce n'est pas une IP littérale -> résolution DNS
    else:
        return url

    # Résolution DNS : toutes les IP doivent être publiques (anti-SSRF)
    for ip_str in _resolve_host(host):
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            continue
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast):
            raise SecurityError(
                f"{host} pointe vers une adresse privée/locale ({ip_str}).")

    return url


def sha256_file(path: str, chunk_size: int = 1 << 20) -> str:
    """Empreinte SHA-256 d'un fichier (lecture par blocs, mémoire constante)."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk_size)
            if not block:
                break
            h.update(block)
    return h.hexdigest()
