# Credential - extracted from password_store.py
"""
Password Store for NLP2CMD — Multi-Backend Credential Reader.

Provides credentials for automated login flows by reading from:
1. Firefox saved passwords (logins.json + NSS decryption via libnss3)
2. KeePassXC CLI (keepassxc-cli)
3. Bitwarden CLI (bw)
4. Environment variables (.env / os.environ)

All passwords are cached in-memory for the session duration only.
No passwords are written to disk.

Usage:
    from nlp2cmd.automation.password_store import get_password_store

    store = get_password_store()
    cred = store.get_credentials("openrouter.ai")
    if cred:
        print(cred.username, cred.password)

Environment variables:
    NLP2CMD_PASSWORD_BACKEND=firefox|keepassxc|bitwarden|env|auto (default: auto)
    NLP2CMD_KEEPASSXC_DB=/path/to/db.kdbx
    NLP2CMD_KEEPASSXC_KEYFILE=/path/to/keyfile (optional)
    NLP2CMD_BITWARDEN_SESSION=<session_key> (from `bw unlock`)
"""

from __future__ import annotations

import ctypes
import ctypes.util
import json
import logging
import os
import shutil
import sqlite3
import subprocess
import tempfile
from base64 import b64decode
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

log = logging.getLogger("nlp2cmd.password_store")


# Second-level labels of country domains, as in "example.co.uk"
_SECOND_LEVEL = {"ac", "co", "com", "edu", "gov", "net", "org"}


def host_of(address: str) -> str:
    """Host name of an address with or without a scheme, in lower case."""
    address = address.lower().strip()
    try:
        host = urlparse(address if "://" in address else f"https://{address}").hostname or ""
    except ValueError:
        return ""
    return host.strip(".")


def service_name(host: str) -> str:
    """Main part of a host name: "github" for "gist.github.com"."""
    labels = host.split(".")
    if len(labels) > 2 and len(labels[-1]) == 2 and labels[-2] in _SECOND_LEVEL:
        return labels[-3]
    return labels[-2] if len(labels) > 1 else host


def same_website(address: str, other: str) -> bool:
    """Compare two addresses or service names.

    A host name matches itself, its subdomains and its parent domains. A name
    without a dot ("github") matches the main part of a host name.
    """
    host, other = host_of(address), host_of(other)
    if not host or not other:
        return False
    if host == other:
        return True
    if "." not in host or "." not in other:
        return service_name(host) == service_name(other)
    return host.endswith(f".{other}") or other.endswith(f".{host}")


@dataclass
class Credential:
    """Single credential entry."""
    url: str
    hostname: str
    username: str
    password: str
    source: str = ""  # "firefox", "keepassxc", "bitwarden", "env"

    def matches_domain(self, domain: str) -> bool:
        """Check if this credential belongs to a website or a service."""
        return same_website(self.hostname or self.url, domain)
