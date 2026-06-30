# key_manager.py
import base64
import json
from pathlib import Path

from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from bb84_sim import run_bb84_and_save, QKD_KEY_FILE

FERNET_KEY_FILE = "current_fernet.key"
KEY_VERSION_FILE = "key_version.txt"


def _load_qkd_bits():
    path = Path(QKD_KEY_FILE)
    if not path.exists():
        # first-time: run QKD simulation
        run_bb84_and_save()
    data = json.loads(path.read_text())
    return data["bits"]


def _derive_fernet_key_from_bits(bits):
    """
    Derive a 32-byte key from QKD bits via HKDF and encode for Fernet.
    """
    bit_string = "".join(str(b) for b in bits).encode("utf-8")
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"qkd-demo-salt",
        info=b"qkd-fernet-key-derivation",
        backend=default_backend(),
    )
    raw_key = hkdf.derive(bit_string)
    return base64.urlsafe_b64encode(raw_key)


def save_new_fernet_key():
    bits = _load_qkd_bits()
    fernet_key = _derive_fernet_key_from_bits(bits)
    Path(FERNET_KEY_FILE).write_bytes(fernet_key)
    print("✔ Saved current Fernet key")
    return fernet_key


def get_current_fernet_key():
    """
    Return the current Fernet key (bytes). If missing, derive and save one.
    """
    path = Path(FERNET_KEY_FILE)
    if not path.exists():
        return save_new_fernet_key()
    return path.read_bytes()


def get_secret_for_tokens() -> str:
    """
    Secret string derived from the Fernet key,
    used to generate deterministic tokens.
    """
    key = get_current_fernet_key()
    # turn key bytes into a short hex string
    return key.hex()[:32]


def _load_key_version() -> int:
    p = Path(KEY_VERSION_FILE)
    if not p.exists():
        p.write_text("1")
        return 1
    try:
        return int(p.read_text().strip())
    except ValueError:
        p.write_text("1")
        return 1


def _save_key_version(v: int):
    Path(KEY_VERSION_FILE).write_text(str(v))


def rotate_key():
    """
    'Rotate' keys by regenerating QKD bits and a fresh Fernet key.
    """
    run_bb84_and_save()   # new QKD bits
    save_new_fernet_key()  # new Fernet key
    v = _load_key_version() + 1
    _save_key_version(v)
    print(f"🔁 Key rotated. New version = {v}")
    return v


def delete_old_key_material():
    """
    For demo we keep only the current material,
    but you could delete older backups here in a real system.
    """
    # nothing special here for now
    print("ℹ No extra key material to delete (demo).")


if __name__ == "__main__":
    print("🔐 Running QKD (BB84) + key derivation...")
    save_new_fernet_key()
    print("✔ Done.")
