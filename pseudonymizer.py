# pseudonymizer.py

import pandas as pd
import json
import os
import uuid

VAULT_FILE = "mapping_vault.json"


def _load_vault():
    """
    Load mapping vault from disk.
    Structure:
    {
        "forward": { "original_value": "token", ... },
        "reverse": { "token": "original_value", ... }
    }
    """
    if not os.path.exists(VAULT_FILE):
        return {"forward": {}, "reverse": {}}

    with open(VAULT_FILE, "r", encoding="utf-8") as f:
        vault = json.load(f)

    # Backward compatibility: if old/flat vault, reset safely
    if not isinstance(vault, dict) or "forward" not in vault or "reverse" not in vault:
        vault = {"forward": {}, "reverse": {}}

    return vault


def _save_vault(vault):
    with open(VAULT_FILE, "w", encoding="utf-8") as f:
        json.dump(vault, f, indent=4, ensure_ascii=False)


def _generate_token():
    """Generate a random token (reversible via vault)."""
    return uuid.uuid4().hex  # 32-char hex string


def pseudonymize_csv(input_path: str, output_path: str):
    """
    Read a CSV, pseudonymize ALL non-empty cells with reversible tokens,
    and update mapping_vault.json so we can recover later.

    input_path  – original CSV
    output_path – pseudonymized CSV
    """

    # Read everything as string so even numbers are pseudonymized
    df = pd.read_csv(input_path, dtype=str).fillna("")

    vault = _load_vault()
    forward = vault["forward"]   # original -> token
    reverse = vault["reverse"]   # token -> original

    # Go through every cell
    for col in df.columns:
        for idx, value in df[col].items():
            value = str(value)

            # Skip truly empty cells
            if value.strip() == "":
                continue

            # If we don't have a token for this value yet, create one
            if value not in forward:
                token = _generate_token()
                # Make sure no collision in reverse
                while token in reverse:
                    token = _generate_token()

                forward[value] = token
                reverse[token] = value

            # Replace cell with token
            df.at[idx, col] = forward[value]

    # Save pseudonymized CSV
    df.to_csv(output_path, index=False)

    # Save updated vault
    _save_vault(vault)

    print(f"✅ Pseudonymization complete → {output_path}")
    print(f"🔐 Vault updated → {VAULT_FILE}")
