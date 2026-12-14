
import os
from pathlib import Path
import subprocess


class SmartFileFinder:
    """Search for files and folders in the user's Windows profile."""

    SKIP_FOLDERS = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        "site-packages",
        "appdata",
        ".cache",
        ".npm",
        ".vscode",
        "temp",
        "temporary internet files",
    }

    MAX_RESULTS = 10

    def __init__(self):
        # One root avoids scanning OneDrive twice because it is
        # normally already inside the user's home directory.
        self.search_roots = [Path.home()]

    def search(self, name, item_type="any"):
        """
        Search for files or folders.
        Exact matches have priority over prefix and partial matches.
        """
        name = name.strip().strip('"').strip("'")

        if not name:
            return []

        target = name.casefold()

        exact_matches = []
        prefix_matches = []
        partial_matches = []
        seen = set()

        for root in self.search_roots:
            if not root.exists():
                continue

            for current_path, dirs, files in os.walk(
                root,
                topdown=True,
                onerror=lambda error: None
            ):
                # Skip unnecessary directories.
                dirs[:] = [
                    directory for directory in dirs
                    if directory.casefold() not in self.SKIP_FOLDERS
                    and not directory.startswith(".")
                ]

                candidates = []

                if item_type in ("any", "folder"):
                    candidates.extend(
                        (directory, Path(current_path) / directory, True)
                        for directory in dirs
                    )

                if item_type in ("any", "file"):
                    candidates.extend(
                        (filename, Path(current_path) / filename, False)
                        for filename in files
                        if not filename.startswith(".")
                    )

                for entry_name, path, is_folder in candidates:
                    key = str(path).casefold()

                    if key in seen:
                        continue

                    seen.add(key)
                    entry = entry_name.casefold()
                    result = (path, is_folder)

                    if entry == target:
                        exact_matches.append(result)
                    elif entry.startswith(target):
                        prefix_matches.append(result)
                    elif target in entry:
                        partial_matches.append(result)

        # Return the best matching category only.
        if exact_matches:
            return exact_matches[:self.MAX_RESULTS]

        if prefix_matches:
            return prefix_matches[:self.MAX_RESULTS]

        return partial_matches[:self.MAX_RESULTS]

    def open_folder(self, folder_name):
        matches = self.search(folder_name, item_type="folder")
        return self._open_match(matches, folder_name, "folder")

    def open_file(self, file_name):
        matches = self.search(file_name, item_type="file")
        return self._open_match(matches, file_name, "file")

    def close_folder(self, folder_name):
        matches = self.search(folder_name, item_type="folder")

        if not matches:
            return {
                "success": False,
                "message": f"Folder '{folder_name}' was not found.",
            }

        if len(matches) > 1:
            return {
                "success": False,
                "message": f"Multiple folders found for '{folder_name}'. Please specify the folder more clearly.",
                "matches": [str(path) for path, _ in matches],
            }

        path, _ = matches[0]

        script = r"""
    $target = [System.IO.Path]::GetFullPath($env:VOICESMART_TARGET_FOLDER).TrimEnd('\')
    $shell = New-Object -ComObject Shell.Application
    $closed = $false

    foreach ($window in $shell.Windows()) {
        try {
            $uri = [System.Uri]$window.LocationURL

            if ($uri.IsFile) {
                $current = [System.IO.Path]::GetFullPath($uri.LocalPath).TrimEnd('\')

                if ($current -ieq $target) {
                    $window.Quit()
                    $closed = $true
                }
            }
        }
        catch {
            continue
        }
    }

    if ($closed) {
        exit 0
    }
    else {
        exit 1
    }
    """

        try:
            env = os.environ.copy()
            env["VOICESMART_TARGET_FOLDER"] = str(path)

            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    script,
                ],
                capture_output=True,
                text=True,
                timeout=10,
                env=env,
            )

            if result.returncode == 0:
                return {
                    "success": True,
                    "message": f"Closed {path.name} folder.",
                }

            return {
                "success": False,
                "message": f"No open Explorer window found for {path.name}.",
            }

        except (OSError, subprocess.TimeoutExpired) as error:
            return {
                "success": False,
                "message": f"Could not close {path.name}: {error}",
            }

    def _open_match(self, matches, name, item_type):

        if not matches:
            return {
                "success": False,
                "message": f"Sorry, {item_type} '{name}' was not found.",
            }

        if len(matches) > 1:
            paths = [str(path) for path, _ in matches]

            return {
                "success": False,
                "message": f"Multiple matches found for '{name}'.",
                "matches": paths,
            }

        path, is_folder = matches[0]

        try:
            os.startfile(str(path))

            return {
                "success": True,
                "message": f"Opening {path.name}.",
                "path": str(path),
            }

        except OSError as error:
            return {
                "success": False,
                "message": f"Could not open {path.name}: {error}",
            }
