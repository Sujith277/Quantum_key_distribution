# ml_risk_model.py
"""
Simple ML-based re-identification risk model.

Given:
 - original CSV
 - pseudonymized CSV (same shape)

We train a classifier to distinguish "true pairs" (same row) from
"false pairs" (mismatched rows). If accuracy is low, re-identification
risk is low — attacker cannot easily link the records.
"""

import itertools
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


def _build_dataset(orig_df: pd.DataFrame, pseudo_df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    # ensure same shape
    assert orig_df.shape == pseudo_df.shape

    n = len(orig_df)

    # positive examples: correct row matches
    pos_pairs = list(range(n))

    # negative examples: shuffled indices
    neg_pairs = []
    shuffled = list(range(n))
    np.random.shuffle(shuffled)
    for i in range(n):
        if shuffled[i] != i:
            neg_pairs.append((i, shuffled[i]))
    # if something accidentally matches, filter it
    neg_pairs = [(i, j) for i, j in neg_pairs if i != j]

    X = []
    y = []

    # build features by concatenating row values as strings, then hashing to numbers
    def row_to_str(row):
        return "|".join(str(v) for v in row.values)

    for i in pos_pairs:
        s1 = row_to_str(orig_df.iloc[i])
        s2 = row_to_str(pseudo_df.iloc[i])
        X.append([hash(s1) % (10 ** 8), hash(s2) % (10 ** 8)])
        y.append(1)

    for i, j in neg_pairs:
        s1 = row_to_str(orig_df.iloc[i])
        s2 = row_to_str(pseudo_df.iloc[j])
        X.append([hash(s1) % (10 ** 8), hash(s2) % (10 ** 8)])
        y.append(0)

    return np.array(X, dtype=float), np.array(y, dtype=int)


def run_risk_model(original_csv: str, pseudonymized_csv: str) -> dict:
    orig_df = pd.read_csv(original_csv)
    pseudo_df = pd.read_csv(pseudonymized_csv)

    X, y = _build_dataset(orig_df, pseudo_df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )

    clf = LogisticRegression()
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)

    if acc < 0.6:
        risk_level = "LOW"
        msg = "LOW RISK — anonymization appears strong against ML re-identification."
    elif acc < 0.8:
        risk_level = "MEDIUM"
        msg = "MEDIUM RISK — attacker can partially learn mappings."
    else:
        risk_level = "HIGH"
        msg = "HIGH RISK — anonymization may be vulnerable."

    result = {
        "accuracy": float(acc),
        "risk_level": risk_level,
        "message": msg,
    }

    print("\n===== ML Re-identification Risk Report =====")
    print(f"🔐 Attack model accuracy: {acc:.3f}")
    print(f"➡ Risk level: {risk_level}")
    print(msg)

    return result


if __name__ == "__main__":
    res = run_risk_model("sample_data.csv", "pseudonymized_data.csv")
