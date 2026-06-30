# reverse_pseudonymizer.py

import pandas as pd
import json
import os

VAULT_FILE = "mapping_vault.json"


def _load_vault():
    if not os.path.exists(VAULT_FILE):
        raise FileNotFoundError(
            f"{VAULT_FILE} not found. Run pseudonymization first to create the vault."
        )

    with open(VAULT_FILE, "r", encoding="utf-8") as f:
        vault = json.load(f)

    if "reverse" not in vault:
        raise ValueError("Vault format invalid: missing 'reverse' mapping.")

    return vault


def recover_csv(input_path: str, output_path: str):
    """
    Take a pseudonymized CSV and recover original values using mapping_vault.json.
    input_path  – pseudonymized CSV
    output_path – recovered CSV (should match original, except for ordering/formatting)
    """

    df = pd.read_csv(input_path, dtype=str).fillna("")
    vault = _load_vault()
    reverse = vault["reverse"]   # token -> original

    for col in df.columns:
        for idx, value in df[col].items():
            value = str(value)

            if value.strip() == "":
                continue

            # If we have the token in reverse map, replace it with original
            if value in reverse:
                df.at[idx, col] = reverse[value]
            else:
                # Token unknown → leave as is
                pass

    df.to_csv(output_path, index=False)

    print(f"♻️  Recovery complete → {output_path}")
