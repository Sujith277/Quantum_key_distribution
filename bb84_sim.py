# bb84_sim.py
import random
import json
from pathlib import Path

QKD_KEY_FILE = "qkd_key.json"


def generate_bits(n: int):
    """Generate n random bits (0 or 1)."""
    return [random.randint(0, 1) for _ in range(n)]


def generate_bases(n: int):
    """Generate n random bases ('+' or 'x')."""
    return [random.choice(["+", "x"]) for _ in range(n)]


def bb84_protocol(n: int = 64):
    """
    Very simple BB84-style key generation.
    This is a didactic simulation, not a full physical QKD protocol.
    """
    alice_bits = generate_bits(n)
    alice_bases = generate_bases(n)
    bob_bases = generate_bases(n)

    bob_results = []
    for bit, a_basis, b_basis in zip(alice_bits, alice_bases, bob_bases):
        if a_basis == b_basis:
            bob_results.append(bit)
        else:
            bob_results.append(random.randint(0, 1))

    # sifted key = positions where bases match
    sifted_key = [
        alice_bits[i]
        for i in range(n)
        if alice_bases[i] == bob_bases[i]
    ]
    return sifted_key


def run_bb84_and_save(n: int = 64, path: str = QKD_KEY_FILE):
    """Run BB84, save the key bits as JSON."""
    key_bits = bb84_protocol(n)
    data = {"bits": key_bits}
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"🔐 QKD key saved to {path}")
    return key_bits


if __name__ == "__main__":
    Path(QKD_KEY_FILE).unlink(missing_ok=True)
    run_bb84_and_save()
