
import csv
import ctypes
import os
import subprocess
import sys
import webbrowser
from pathlib import Path
from ctypes import wintypes
import urllib.request
import json
from urllib.parse import urlparse



class DesktopAutomation:
    """Manage approved applications, websites and project paths."""

    def __init__(self):

        # Approved applications
        self.applications = {
            "notepad": ["notepad.exe"],
            "calculator": ["calc.exe"],
            "paint": ["mspaint.exe"],
            "file explorer": ["explorer.exe"],
            "command prompt": ["cmd.exe"],
            "powershell": ["powershell.exe"],
            "vs code": ["code"],
            "chrome": ["cmd.exe", "/c", "start", "", "chrome"],
            "edge": ["cmd.exe", "/c", "start", "", "msedge"],
            "word": ["cmd.exe", "/c", "start", "", "winword"],
            "excel": ["cmd.exe", "/c", "start", "", "excel"],
        }

        # Alternative names
        self.aliases = {
            "calc": "calculator",
            "explorer": "file explorer",
            "cmd": "command prompt",
            "vscode": "vs code",
            "visual studio code": "vs code",
            "google chrome": "chrome",
            "microsoft edge": "edge",
        }

        # Process names used for graceful closing
        self.process_names = {
            "notepad": "notepad.exe",
            "calculator": "CalculatorApp.exe",
            "paint": "mspaint.exe",
            "vs code": "Code.exe",
            "chrome": "chrome.exe",
            "edge": "msedge.exe",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
        }

        # Approved websites
        self.websites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "gmail": "https://mail.google.com/mail/u/0/#inbox",
            "github": "https://github.com",
            "chatgpt": "https://chatgpt.com",
        }

        # Common English, Hindi and Marathi target aliases
        self.target_aliases = {
            # Applications
            "notepad": (
                "notepad", "note pad", "नोटपैड", "नोट पैड",
                "नोटपॅड", "नोट पॅड", "नोट पट", "नोड पॅड",
            ),
            "calculator": (
                "calculator", "calc", "कैलकुलेटर",
                "कॅल्क्युलेटर", "कॅल्क्युलेटर",
            ),
            "paint": (
                "paint", "mspaint", "पेंट",
            ),
            "file explorer": (
                "file explorer", "explorer", "फाइल एक्सप्लोरर",
                "फाईल एक्सप्लोरर",
            ),
            "command prompt": (
                "command prompt", "cmd", "कमांड प्रॉम्प्ट",
            ),
            "powershell": (
                "powershell", "पावरशेल",
            ),
            "vs code": (
                "vs code", "vscode", "visual studio code",
                "वी एस कोड", "व्ही एस कोड",
            ),
            "chrome": (
                "chrome", "google chrome", "क्रोम",
                "गूगल क्रोम",
            ),
            "edge": (
                "edge", "microsoft edge", "एज",
                "माइक्रोसॉफ्ट एज",
            ),
            "word": (
                "word", "microsoft word", "वर्ड",
                "माइक्रोसॉफ्ट वर्ड",
            ),
            "excel": (
                "excel", "microsoft excel", "एक्सेल",
                "माइक्रोसॉफ्ट एक्सेल",
            ),

            # Websites
            "youtube": (
                "youtube", "you tube", "यूट्यूब",
                "यु ट्यूब", "युट्युब",
            ),
            "google": (
                "google", "गूगल", "गुगल",
            ),
            "gmail": (
                "gmail", "जीमेल", "जी मेल",
            ),
            "github": (
                "github", "git hub", "गिटहब",
                "गिथब", "गीथब",
            ),
            "chatgpt": (
                "chatgpt", "chat gpt", "चैटजीपीटी",
                "चैट जीपीटी",
            ),
        }


        # Configured project folders
        self.configured_paths = {
            "django project": (
                Path.home()
                / "OneDrive"
                / "Desktop"
                / "Django"
                / "myproject"
            ),
            "voicesmartassistant": (
                Path.home()
                / "Downloads"
                / "VoiceSmartAssistant_Background"
                / "VoiceSmartAssistant"
            ),
        }

    def normalize_name(self, name):
        name = str(name or "").strip().lower()
        return self.aliases.get(name, name)


    # ---------------- OPEN APPLICATION ----------------

    def open_application(self, app_name):

        name = self.normalize_name(app_name)

        command = self.applications.get(name)

        if command is None:
            return {
                "success": False,
                "message": f"{name} is not an approved application."
            }

        try:
            # Special handling for Windows applications
            if os.name == "nt" and command[0] == "cmd.exe":
                subprocess.Popen(
                    command,
                    shell=False,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )
            else:
                subprocess.Popen(
                    command,
                    shell=False
                )

            return {
                "success": True,
                "message": f"Opening {name}."
            }

        except FileNotFoundError:
            return {
                "success": False,
                "message": f"{name} is not installed or cannot be found."
            }

        except (OSError, ValueError) as error:
            return {
                "success": False,
                "message": f"Could not open {name}: {error}"
            }


    # ---------------- OPEN WEBSITE ----------------



    def open_website(self, site_name):

        name = str(site_name or "").strip().lower()
        url = self.websites.get(name)

        if not url:
            return {
                "success": False,
                "message": f"{name} is not an approved website."
            }

        chrome_paths = [
            Path(os.environ.get("PROGRAMFILES", "C:/Program Files"))
            / "Google/Chrome/Application/chrome.exe",

            Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)"))
            / "Google/Chrome/Application/chrome.exe",

            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Google/Chrome/Application/chrome.exe",
        ]

        try:
            chrome_path = next(
                (path for path in chrome_paths if path.is_file()),
                None
            )

            if chrome_path is None:
                return {
                    "success": False,
                    "message": "Google Chrome installation was not found."
                }

            # Dedicated VoiceSmart Chrome profile
            profile_path = (
                Path(os.environ["LOCALAPPDATA"])
                / "VoiceSmartAssistant"
                / "ChromeProfile"
            )

            profile_path.mkdir(parents=True, exist_ok=True)

            subprocess.Popen([
                str(chrome_path),
                "--remote-debugging-port=9222",
                f"--user-data-dir={profile_path}",
                "--no-first-run",
                "--no-default-browser-check",
                url,
            ])

            return {
                "success": True,
                "message": f"Opening {name} in VoiceSmart Chrome."
            }

        except (OSError, ValueError) as error:
            return {
                "success": False,
                "message": f"Could not open {name}: {error}"
            }

    def close_website_tab(self, site_name):
        website_domains = {
            "youtube": ["youtube.com"],
            "google": ["google.com"],
            "gmail": ["mail.google.com", "workspace.google.com"],
            "github": ["github.com"],
            "chatgpt": ["chatgpt.com", "chat.openai.com"],
        }

        name = str(site_name or "").strip().lower()
        if name == "chat gpt":
            name = "chatgpt"

        domains = website_domains.get(name)

        if not domains:
            return {
                "success": False,
                "message": f"I don't know the website {name}."
            }

        try:
            with urllib.request.urlopen(
                "http://127.0.0.1:9222/json",
                timeout=3
            ) as response:
                tabs = json.loads(response.read().decode("utf-8"))

            for tab in tabs:
                if tab.get("type") != "page":
                    continue

                hostname = urlparse(tab.get("url", "")).hostname or ""

                matches = any(
                    hostname == domain or hostname.endswith("." + domain)
                    for domain in domains
                )

                if matches:
                    tab_id = tab.get("id")

                    close_url = (
                        f"http://127.0.0.1:9222/json/close/{tab_id}"
                    )

                    with urllib.request.urlopen(
                        close_url,
                        timeout=3
                    ) as response:
                        response.read()

                    return {
                        "success": True,
                        "message": f"Closed the {name} tab."
                    }

            return {
                "success": False,
                "message": f"No open {name} tab was found."
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Could not close the website tab: {error}"
            }

        # ---------------- OPEN FILE OR FOLDER ----------------

    def open_path(self, path):

        try:
            target = Path(path).expanduser().resolve()
        except (OSError, RuntimeError, TypeError) as error:
            return {
                "success": False,
                "message": f"Invalid path: {error}"
            }

        if not target.exists():
            return {
                "success": False,
                "message": f"Path not found: {target}"
            }

        try:
            if os.name == "nt":
                os.startfile(str(target))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(target)])
            else:
                subprocess.Popen(["xdg-open", str(target)])

            return {
                "success": True,
                "message": f"Opening {target.name or target}."
            }

        except OSError as error:
            return {
                "success": False,
                "message": f"Could not open path: {error}"
            }

    # ---------------- OPEN CONFIGURED PROJECT ----------------

    def open_configured_path(self, name, editor=None):

        name = str(name or "").strip().lower()
        path = self.configured_paths.get(name)

        if path is None:
            return {
                "success": False,
                "message": f"No configured path for {name}."
            }

        if not path.exists():
            return {
                "success": False,
                "message": f"Project folder not found: {path}"
            }

        if not editor:
            return self.open_path(path)

        editors = {
            "vs code": "code",
            "visual studio code": "code",
            "notepad": "notepad.exe",
        }

        executable = editors.get(editor.lower().strip())

        if not executable:
            return {
                "success": False,
                "message": f"{editor} is not an approved editor."
            }

        try:
            subprocess.Popen(
                [executable, str(path)],
                shell=False
            )

            return {
                "success": True,
                "message": f"Opening {name} in {editor}."
            }

        except OSError as error:
            return {
                "success": False,
                "message": f"Could not open project: {error}"
            }

    # ---------------- FIND RUNNING PROCESS ----------------

    @staticmethod
    def get_process_ids(image_name):

        result = subprocess.run(
            [
                "tasklist",
                "/FI", f"IMAGENAME eq {image_name}",
                "/FO", "CSV",
                "/NH"
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

        if result.returncode != 0:
            return []

        pids = []

        for row in csv.reader(result.stdout.splitlines()):
            if (
                len(row) >= 2
                and row[0].strip().lower() == image_name.lower()
            ):
                try:
                    pids.append(int(row[1]))
                except ValueError:
                    continue

        return pids



    @staticmethod
    def request_window_close(pid, expected_title=None):

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        WM_CLOSE = 0x0010
        closed_requests = []

        callback_type = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HWND,
            wintypes.LPARAM
        )

        user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND,
            ctypes.POINTER(wintypes.DWORD)
        ]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD

        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL

        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int

        user32.GetWindowTextW.argtypes = [
            wintypes.HWND,
            wintypes.LPWSTR,
            ctypes.c_int
        ]
        user32.GetWindowTextW.restype = ctypes.c_int

        user32.PostMessageW.argtypes = [
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM
        ]
        user32.PostMessageW.restype = wintypes.BOOL

        user32.EnumWindows.argtypes = [
            callback_type,
            wintypes.LPARAM
        ]
        user32.EnumWindows.restype = wintypes.BOOL

        def callback(hwnd, _):
            window_pid = wintypes.DWORD()

            user32.GetWindowThreadProcessId(
                hwnd,
                ctypes.byref(window_pid)
            )

            if not user32.IsWindowVisible(hwnd):
                return True

            title_length = user32.GetWindowTextLengthW(hwnd)
            title_buffer = ctypes.create_unicode_buffer(title_length + 1)

            user32.GetWindowTextW(
                hwnd,
                title_buffer,
                title_length + 1
            )

            window_title = title_buffer.value.strip()

            pid_match = window_pid.value == pid

            title_match = (
                expected_title is not None
                and window_title.casefold() == expected_title.casefold()
            )

            if pid_match or title_match:
                if user32.PostMessageW(hwnd, WM_CLOSE, 0, 0):
                    closed_requests.append(hwnd)

            return True

        callback_ref = callback_type(callback)
        user32.EnumWindows(callback_ref, 0)

        return len(closed_requests)


    # ---------------- CLOSE APPLICATION ----------------


    def close_application(self, app_name):

        # Normalize application name
        name = self.normalize_name(app_name)

        website_names = {
            "google",
            "youtube",
            "gmail",
            "github",
            "chatgpt",
            "chat gpt",
        }

        if name in website_names:
            return self.close_website_tab(name)


        # Find approved process
        process_name = self.process_names.get(name)

        if not process_name:
            return {
                "success": False,
                "message": f"No approved graceful-close action for {name}."
            }

        if os.name != "nt":
            return {
                "success": False,
                "message": "Closing applications supports Windows only."
            }

        try:
            pids = self.get_process_ids(process_name)

            if not pids:
                return {
                    "success": False,
                    "message": f"{name} is not running."
                }

            total_closed = 0

            for pid in pids:
                total_closed += self.request_window_close(
                    pid,
                    "Calculator" if name == "calculator" else None
                )

            if total_closed == 0:
                return {
                    "success": False,
                    "message": f"No closable window found for {name}."
                }

            return {
                "success": True,
                "message": f"Close request sent to {name}. Save your work if prompted."
            }

        except (OSError, subprocess.TimeoutExpired) as error:
            return {
                "success": False,
                "message": f"Could not close {name}: {error}"
            }
