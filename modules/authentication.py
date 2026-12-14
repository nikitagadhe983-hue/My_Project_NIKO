
import hashlib
import hmac
import json
import os
import secrets
from getpass import getpass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
AUTH_FILE = PROJECT_ROOT / "data" / "auth.json"

ITERATIONS = 600_000


def _save_password(password):
    if not password or len(password) < 10:
        raise ValueError("Password must contain at least 10 characters.")

    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)

    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS,
    )

    record = {
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
        "iterations": ITERATIONS,
    }

    AUTH_FILE.write_text(
        json.dumps(record, indent=2),
        encoding="utf-8",
    )

    # Restrict access to the file on Windows where supported.
    try:
        os.chmod(AUTH_FILE, 0o600)
    except OSError:
        pass


def setup_password():
    """Run once to configure the deletion authorization password."""
    if AUTH_FILE.exists():
        print("A password is already configured.")
        return

    password = getpass("Create a security password: ")
    confirm = getpass("Enter it again: ")

    if password != confirm:
        print("Passwords do not match.")
        return

    try:
        _save_password(password)
        print("Security password configured.")
    except ValueError as error:
        print(error)


def authenticate():
    """Return True only when the configured password is correct."""
    if not AUTH_FILE.is_file():
        print("No security password configured. Deletion denied.")
        return False

    try:
        record = json.loads(AUTH_FILE.read_text(encoding="utf-8"))
        salt = bytes.fromhex(record["salt"])
        expected = bytes.fromhex(record["password_hash"])
        iterations = int(record["iterations"])

        if iterations < 100_000 or iterations > 2_000_000:
            return False

        password = getpass("Enter your security password: ")

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )

        return hmac.compare_digest(actual, expected)

    except (OSError, ValueError, KeyError, TypeError):
        print("Security configuration error. Deletion denied.")
        return False


if __name__ == "__main__":
    setup_password()
