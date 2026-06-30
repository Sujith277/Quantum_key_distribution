# differential_privacy.py
import numpy as np
import pandas as pd
from typing import Iterable, Optional


def _laplace_noise(scale: float, size: int):
    return np.random.laplace(loc=0.0, scale=scale, size=size)


def apply_dp_to_csv(
    input_path: str,
    output_path: str,
    epsilon: float = 1.0,
    columns: Optional[Iterable[str]] = None,
):
    """
    Add Laplace noise to numeric columns to simulate Differential Privacy.
    This is a simple ε-DP style mechanism for demonstration.
    """
    df = pd.read_csv(input_path)

    if columns is None:
        columns = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    if not columns:
        # nothing numeric, just copy
        df.to_csv(output_path, index=False)
        return

    for col in columns:
        col_range = df[col].max() - df[col].min()
        if col_range == 0:
            col_range = 1.0
        scale = col_range / epsilon
        noise = _laplace_noise(scale=scale, size=len(df[col]))
        df[col] = df[col] + noise

    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    apply_dp_to_csv("pseudonymized_data.csv", "dp_protected_data.csv", epsilon=1.0)
    print("✔ DP-protected CSV saved to dp_protected_data.csv")
