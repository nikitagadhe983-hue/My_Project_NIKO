
import os
from pathlib import Path


# Add only specific folders you intentionally want to manage.
# Example: Path.home() / "Documents" / "AssistantSandbox"
ALLOWED_DELETE_ROOTS = [
    Path.home() / "Documents" / "AssistantSandbox",
]

PROTECTED_PATHS = [
    Path("C:/"),
    Path("D:/"),
    Path(os.environ.get("WINDIR", r"C:\Windows")),
    Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
    Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
]


def _is_inside(path, parent):
    """True when path is parent itself or is inside parent."""
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False



def validate_delete_target(target):
    """
    Validate a deletion target.

    Returns (True, message) or (False, reason).
    Does not delete anything.
    """
    raw_target = Path(target)

    if raw_target.is_symlink():
        return False, "Symbolic links cannot be deleted."

    try:
        target = raw_target.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        return False, "Target does not exist or cannot be resolved."

    if target == Path(target.anchor):
        return False, "Drive roots cannot be deleted."

    if not target.exists():
        return False, "Target does not exist."

    # Do not allow deleting protected paths or their contents.
    for protected in PROTECTED_PATHS:
        try:
            protected = protected.resolve(strict=False)
        except (OSError, RuntimeError):
            continue

        if _is_inside(target, protected):
            return False, f"Protected location: {protected}"

    # Require an explicit authorized root.
    allowed = False

    for root in ALLOWED_DELETE_ROOTS:
        try:
            root = root.resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            continue

        # Never allow deleting the authorized root itself.
        if target != root and _is_inside(target, root):
            allowed = True
            break

    if not allowed:
        return False, "Target is outside authorized deletion folders."

    if target.is_symlink():
        return False, "Symbolic links cannot be deleted."

    return True, f"Target validated: {target}"
