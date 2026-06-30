# vault_crypto.py
"""
Encrypts/decrypts the mapping vault using the Fernet key
(which is derived from the simulated QKD key).
"""

import json
import os
from cryptography.fernet import Fernet

from key_manager import get_current_fernet_key

VAULT_ENC = "mapping_vault.enc"


def _get_fernet() -> Fernet:
    key = get_current_fernet_key()
    return Fernet(key)


def save_vault(vault: dict):
    """Encrypt the vault dict and store it on disk."""
    f = _get_fernet()
    plaintext = json.dumps(vault, indent=2).encode("utf-8")
    token = f.encrypt(plaintext)
    with open(VAULT_ENC, "wb") as fh:
        fh.write(token)


def load_vault() -> dict:
    """Decrypt the vault from disk. If missing, return empty dict."""
    if not os.path.exists(VAULT_ENC):
        return {}
    f = _get_fernet()
    token = open(VAULT_ENC, "rb").read()
    plaintext = f.decrypt(token)
    return json.loads(plaintext.decode("utf-8"))


def vault_exists() -> bool:
    return os.path.exists(VAULT_ENC)
