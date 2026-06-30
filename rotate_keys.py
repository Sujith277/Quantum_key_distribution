from bb84_sim import bb84_protocol
from key_manager import (
    save_qkd_key,
    generate_fernet_key,
    save_current_fernet_key,
    update_key_version,
)

print("🔐 Running QKD (BB84)...")
qkd_key = bb84_protocol()
save_qkd_key(qkd_key)

print("🔑 Generating Fernet key...")
new_fernet_key = generate_fernet_key()
save_current_fernet_key(new_fernet_key)

update_key_version()

print("\n✔ Key rotation completed successfully")
