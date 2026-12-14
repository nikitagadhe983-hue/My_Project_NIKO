"""VoiceSmart Assistant: background voice assistant (Windows).
Say: 'Hey VoiceSmart' followed by a command. No dashboard is opened.
Speech recognition currently uses Google's online speech service.
"""
import datetime
import os
import re
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import pyttsx3
import requests
import speech_recognition as sr
from modules.command_processing import CommandProcessor
from modules.file_finder import SmartFileFinder
from modules.desktop_automation import DesktopAutomation
from modules.voice_feedback import VoiceFeedback

APP_NAME = "VoiceSmart Assistant"
WAKE_PHRASES = (
    "hey voicesmart", "hey voice smart", "hi voicesmart", "hello voicesmart",
    "हे व्हॉइस स्मार्ट", "हे व्हॉइसस्मार्ट", "हाय व्हॉइस स्मार्ट",
    "ए व्हॉइस स्मार्ट", "हे व्हॉइस स्मार्ट"
)
LANGUAGES = {"English": "en-IN", "Hindi": "hi-IN", "Marathi": "mr-IN"}

class VoiceSmart:
    def __init__(self):
        self.recognizer = sr.Recognizer()

        # Microphone noise and sensitivity settings
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.energy_threshold = 300

        # Speech timing
        self.recognizer.pause_threshold = 0.8
        self.recognizer.non_speaking_duration = 0.5
        self.recognizer.phrase_threshold = 0.3

        self.voice_feedback = VoiceFeedback(rate=175)
        self.language = os.getenv("VOICESMART_LANGUAGE", "English")
        self.lang_code = LANGUAGES.get(self.language, "en-IN")
        self.ollama_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2")
        self.home = Path.home()
        self.command_processor = CommandProcessor()
        self.paused = False
        self.file_finder = SmartFileFinder()
        self.desktop = DesktopAutomation()
        self.voice_muted = False
        
    def say(self, text):
        """Print and queue spoken feedback."""

        print(f"VoiceSmart: {text}", flush=True)

        self.voice_feedback.speak(text)

    def listen_once(self, timeout=3, phrase_time_limit=6):
        try:
            with sr.Microphone() as source:
                start_time = time.perf_counter()

                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                listen_time = time.perf_counter() - start_time

            recognition_start = time.perf_counter()

            result = self.recognizer.recognize_google(
                audio,
                language=self.lang_code
            ).strip()

            recognition_time = time.perf_counter() - recognition_start

            print(
                f"[VOICE TIMING] Recording: {listen_time:.2f}s | "
                f"Google recognition: {recognition_time:.2f}s",
                flush=True
            )

            return result

        except sr.WaitTimeoutError:
            return ""

        except sr.UnknownValueError:
            return ""

        except sr.RequestError as exc:
            print(f"Speech recognition service error: {exc}", flush=True)
            return ""

        except (OSError, AttributeError) as exc:
            self.say(
                f"I cannot access the microphone. Check your microphone settings. {exc}"
            )
            raise
    @staticmethod
    def normalize(text):
        return re.sub(r"[^\w\s.-]", " ", text.lower()).strip()


    def has_wake_phrase(self, text):
        normalized = self.normalize(text)
        return any(self.normalize(phrase) in normalized for phrase in WAKE_PHRASES)

    def remove_wake_phrase(self, text):
        for phrase in sorted(WAKE_PHRASES, key=len, reverse=True):
            text = re.sub(re.escape(phrase), "", text, flags=re.IGNORECASE)
        return text.strip(" ,.!?-")

    def open_app(self, name):

        result = self.desktop.open_application(name)

        print(result["message"], flush=True)
        self.say(result["message"])

        return result["success"]

    def close_app(self, name):

        result = self.desktop.close_application(name)

        print(result["message"], flush=True)
        self.say(result["message"])

        return result["success"]

    def find_files(self, requested_name):
        # Search only common user folders; avoid scanning the whole drive.
        roots = [self.home / "Desktop", self.home / "Documents", self.home / "Downloads"]
        term = requested_name.lower().strip()
        matches = []
        for root in roots:
            if not root.exists():
                continue
            try:
                for path in root.rglob("*"):
                    if path.is_file() and term in path.name.lower():
                        matches.append(path)
                        if len(matches) >= 10:
                            break
            except (PermissionError, OSError):
                continue
            if len(matches) >= 10:
                break
        if not matches:
            self.say(f"I couldn't find a file matching {requested_name} in Desktop, Documents, or Downloads.")
            return
        print("Matches:")
        for i, path in enumerate(matches, 1):
            print(f"{i}. {path}")
        self.say(f"I found {len(matches)} matching file or files. I printed their locations.")
    
    
    def find_and_open_folder(self, folder_name):
        """Search for a folder on the PC and open it if found."""

        folder_name = folder_name.strip().strip('"').strip("'")

        if not folder_name:
            self.say("Please tell me the folder name.")
            return

        # Search inside the current Windows user's folders
        search_roots = [
            Path.home(),
            Path.home() / "OneDrive",
        ]

        # Remove duplicate search roots
        unique_roots = []
        seen_roots = set()

        for root in search_roots:
            if root.exists():
                root_key = str(root.resolve()).lower()
                if root_key not in seen_roots:
                    unique_roots.append(root)
                    seen_roots.add(root_key)

        # Avoid unnecessary or very large folders
        skip_folders = {
            "node_modules",
            ".git",
            ".venv",
            "venv",
            "__pycache__",
            "site-packages",
            "appdata",
        }

        target = folder_name.casefold()
        exact_matches = []
        partial_matches = []

        self.say(f"Searching for the folder {folder_name}.")

        for root in unique_roots:
            for current_path, dirs, files in os.walk(
                root, topdown=True, onerror=lambda error: None
            ):
                # Do not enter unnecessary folders
                dirs[:] = [
                    directory for directory in dirs
                    if directory.casefold() not in skip_folders
                    and not directory.startswith(".")
                ]

                for directory in dirs:
                    full_path = Path(current_path) / directory

                    if directory.casefold() == target:
                        exact_matches.append(full_path)
                    elif target in directory.casefold():
                        partial_matches.append(full_path)

        # Prefer exact matches
        matches = exact_matches if exact_matches else partial_matches

        # Remove duplicate paths
        unique_matches = []
        seen_paths = set()

        for path in matches:
            path_key = str(path).casefold()
            if path_key not in seen_paths:
                unique_matches.append(path)
                seen_paths.add(path_key)

        if not unique_matches:
            message = (
                f"Sorry, the folder {folder_name} was not found "
                "in your Windows user folders."
            )
            print(message, flush=True)
            self.say(message)
            return

        if len(unique_matches) > 1:
            print("I found multiple matching folders:", flush=True)

            for index, path in enumerate(unique_matches[:10], start=1):
                print(f"{index}. {path}", flush=True)

            self.say(
                "I found multiple matching folders. "
                "Please check the folder paths in the terminal."
            )
            return

        # Open the found folder in Windows File Explorer
        folder_path = unique_matches[0]

        try:
            os.startfile(str(folder_path))
            message = f"Folder found. Opening {folder_path.name}."
            print(message, flush=True)
            self.say(message)

        except OSError as error:
            print(f"Could not open folder: {error}", flush=True)
            self.say("I found the folder, but I could not open it.")

    
    def ask_local_ai(self, prompt):
        try:
            response = requests.post(self.ollama_url, json={
                "model": self.ollama_model,
                "messages": [
                    {"role": "system", "content": "You are VoiceSmart, a concise helpful desktop assistant. Answer in the user's language. Never claim you performed computer actions; the app handles actions separately."},
                    {"role": "user", "content": prompt}
                ],
                "stream": False
            }, timeout=90)
            response.raise_for_status()
            answer = response.json().get("message", {}).get("content", "").strip()
            self.say(answer or "I couldn't get an answer from the local AI model.")
        except requests.RequestException:
            self.say("Local AI is unavailable. Start Ollama and make sure the llama3.2 model is installed.")

    def execute(self, command):
        """Process voice commands and route them to the correct module."""

        parsed = self.command_processor.process(command)

        if not isinstance(parsed, dict):
            self.say("Please repeat your command with more details.")
            return

        if not parsed.get("success", False):
            self.say("I didn't understand that command. Please try again.")
            return

        intent = parsed.get("intent")
        target = parsed.get("target")

        print(
            f"Command intent: {intent} | Target: {target}",
            flush=True
        )

        if not parsed["success"]:
            self.ask_local_ai(command)
            return

        # Module 1 / listening controls
        if intent == "pause_assistant":
            self.paused = True
            self.say("Assistant paused. Say start to resume.")
            return

        if intent == "resume_assistant":
            if self.paused:
                self.paused = False
                self.say("Assistant resumed. I am listening.")
            else:
                self.say("Assistant is already running.")
            return

        # Module 4 / Voice Feedback controls

        if intent == "mute_voice":
            self.voice_feedback.mute()
            print("Voice feedback muted.", flush=True)
            return

        if intent == "unmute_voice":
            self.voice_feedback.unmute()
            self.say("Voice feedback enabled.")
            return

        if intent == "stop_speaking":
            self.voice_feedback.stop()
            print("Speech stop requested.", flush=True)
            return

        if intent == "set_speech_rate":
            try:
                rate = int(target)
                self.voice_feedback.set_rate(rate)
                self.say(f"Speech rate set to {rate}.")

            except (ValueError, TypeError) as error:
                self.say(f"Invalid speech rate: {error}")

            return

        if intent == "invalid_speech_rate":
            self.say("Speech rate must be between 80 and 250.")
            return

        # Module 3 / configured project paths
        if intent == "open_configured_path":
            action = self.desktop.open_configured_path(
                target,
                editor=parsed.get("editor")
            )

            print(action["message"], flush=True)
            self.say(action["message"])
            return
        # Open approved websites
        if intent == "open_website":
            result = self.desktop.open_website(target)

            print(result["message"], flush=True)
            self.say(result["message"])
            return
        
        # Module 3 / applications and websites
        if intent == "open_application":

            # Normalize common website names
            website_target = str(target or "").lower().strip()

            website_aliases = {
                "chat gpt": "chatgpt",
                "chatgpt": "chatgpt",
            }

            website_target = website_aliases.get(
                website_target,
                website_target
            )

            # First check whether it is an approved website
            result = self.desktop.open_website(website_target)

            if result["success"]:
                print(result["message"], flush=True)
                self.say(result["message"])
                return

            # Otherwise, try opening an approved application
            if self.open_app(target):
                return

            self.say(
                f"I don't have an approved action for {target} yet."
            )
            return

        # Module 5 / open a folder
        if intent == "open_folder":
            if not target:
                self.say("Please tell me the folder name.")
                return

            action = self.file_finder.open_folder(target)

            print(action["message"], flush=True)
            self.say(action["message"])

            for index, path in enumerate(
                action.get("matches", []), start=1
            ):
                print(f"{index}. {path}", flush=True)

            return
        # Close a specific folder
        if intent == "close_folder":
            if not target:
                self.say("Please tell me the folder name.")
                return

            action = self.file_finder.close_folder(target)

            print(action["message"], flush=True)
            self.say(action["message"])

            return

        # Module 5 / search files
        if intent == "search_file":
            if not target:
                self.say("Please tell me the file name.")
                return

            matches = self.file_finder.search(
                target,
                item_type="file"
            )

            if not matches:
                message = f"I could not find a file matching {target}."
                print(message, flush=True)
                self.say(message)
                return

            print("Matching files:", flush=True)

            for index, (path, _) in enumerate(matches, start=1):
                print(f"{index}. {path}", flush=True)

            self.say(
                f"I found {len(matches)} matching files. "
                "Their locations are displayed in the terminal."
            )
            return

        # Module 5 / open a file
        if intent == "open_file":
            if not target:
                self.say("Please tell me the file name.")
                return

            action = self.file_finder.open_file(target)

            print(action["message"], flush=True)
            self.say(action["message"])

            for index, path in enumerate(
                action.get("matches", []), start=1
            ):
                print(f"{index}. {path}", flush=True)

            return

        # Module 3 / close application
        if intent == "close_application":
            if not target:
                self.say("Please tell me which application to close.")
                return

            self.close_app(target)
            return

        # Time and date
        if intent == "tell_time":
            self.say(
                datetime.datetime.now().strftime("It is %I:%M %p.")
            )
            return

        if intent == "tell_date":
            self.say(
                datetime.datetime.now().strftime(
                    "Today is %A, %d %B %Y."
                )
            )
            return

        # Future modules
        if intent == "capture_point":
            self.say("Lecture Point Capture is not connected yet.")
            return

        if intent == "convert_pdf":
            if not target:
                self.say("Please tell me the PDF filename.")
            else:
                self.say("PDF-to-Word conversion is not connected yet.")
            return

        if intent == "explain_notes":
            self.ask_local_ai(command)
            return

        if intent == "exit_assistant":
            self.say("VoiceSmart is stopping.")
            raise SystemExit

        self.ask_local_ai(command) 

    def run(self):
        self.say("VoiceSmart is running in the background. Say Hey VoiceSmart, then your command. Press Ctrl+C in this terminal to stop.")
        try:
            with sr.Microphone() as source:
                print("Calibrating microphone noise...", flush=True)
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as exc:
            self.say(f"Microphone setup failed: {exc}")
            return
        while True:
            try:
                heard = self.listen_once(timeout=4, phrase_time_limit=7)
                if not heard:
                    continue
                print(f"Heard: {heard}", flush=True)
            
                # While paused, accept resume commands
                if self.paused:
                    heard_command = self.normalize(heard)

                    if self.has_wake_phrase(heard):
                        heard_command = self.normalize(
                            self.remove_wake_phrase(heard)
                        )

                    resume_commands = (
                        "start",
                        "resume",
                        "start listening",
                        "voicesmart start",
                        "voice smart start"
                    )

                    if heard_command in resume_commands:
                        self.execute("start")

                    continue
                                
                if self.has_wake_phrase(heard):
                    command = self.remove_wake_phrase(heard)

                    if not command:
                        self.say("Yes? I'm listening.")
                        command = self.listen_once(
                            timeout=7,
                            phrase_time_limit=12
                        )

                    if command:
                        print(f"Command: {command}", flush=True)
                        self.execute(command)

                else:
                    parsed_command = self.command_processor.process(heard)

                    if (
                        isinstance(parsed_command, dict)
                        and parsed_command.get("success", False)
                    ):
                        print(f"Direct command: {heard}", flush=True)
                        self.execute(heard)
            except KeyboardInterrupt:
                self.say("Goodbye.")
                break
            except SystemExit:
                break
            except Exception as exc:
                print(f"Assistant error: {exc}", flush=True)
                time.sleep(1)

if __name__ == "__main__":
    if os.name != "nt":
        print("This background setup is designed for Windows.")
    try:
        VoiceSmart().run()
    except KeyboardInterrupt:
        pass
