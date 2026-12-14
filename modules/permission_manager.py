
from pathlib import Path

from modules.authentication import authenticate
from modules.file_safety import validate_delete_target


def request_delete_permission(target):
    """Check authorization and simulate a deletion safely."""

    print("\n=== Secure Deletion Request ===")

    # Step 1: Validate the target before requesting credentials.
    safe, message = validate_delete_target(target)

    if not safe:
        print("BLOCKED:", message)
        return False

    print(message)

    # Step 2: Verify the user's identity.
    if not authenticate():
        print("Authentication failed. Request cancelled.")
        return False

    # Step 3: Ask for a separate, explicit confirmation.
    print(f"\nYou requested to delete:\n{Path(target).resolve()}")
    confirmation = input(
        'Type DELETE to confirm, or anything else to cancel: '
    ).strip()

    if confirmation != "DELETE":
        print("Cancelled. Nothing was deleted.")
        return False

    # Step 4: Simulation only. No filesystem deletion occurs.
    print("SIMULATION ONLY: All checks passed.")
    print("No file or folder has been deleted.")
    return True
