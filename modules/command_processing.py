
# # # import re
# # # import logging
# # # from dataclasses import dataclass
# # # from typing import Optional

# # # logging.basicConfig(
# # #     level=logging.INFO,
# # #     format="%(asctime)s - %(levelname)s - %(message)s"
# # # )


# # # @dataclass
# # # class CommandResult:
# # #     intent: str
# # #     target: Optional[str] = None
# # #     message: str = ""


# # # class CommandProcessor:
# # #     """Convert recognized speech into structured commands."""

# # #     def __init__(self):
# # #         self.last_intent = None

# # #         # Common phrases that mean the same thing
# # #         self.aliases = {
# # #             "calculator kholo": "open calculator",
# # #             "notepad kholo": "open notepad",
# # #             "calculator khol": "open calculator",
# # #             "notepad khol": "open notepad",
# # #             "calculator band karo": "close calculator",
# # #             "notepad band karo": "close notepad",
# # #             "awaaz band karo": "mute voice",
# # #             "bolna band karo": "stop speaking",
# # #             "dobara shuru karo": "resume assistant",
# # #             "punha suru kara": "resume assistant",
# # #             "calculator ughada": "open calculator",
# # #             "notepad ughada": "open notepad",
# # #             "calculator band kara": "close calculator",
# # #         }

# # #         # Remove polite words before processing
# # #         self.polite_prefixes = (
# # #             "please ",
# # #             "can you ",
# # #             "could you ",
# # #             "would you ",
# # #             "hey voicesmart ",
# # #             "hey voice smart ",
# # #             "voice smart ",
# # #             "voicesmart ",
# # #         )

# # #     def normalize(self, text: str) -> str:
# # #         """Normalize speech before matching commands."""
# # #         text = text.lower().strip()
# # #         text = re.sub(r"[^\w\s.-]", "", text)
# # #         text = re.sub(r"\s+", " ", text).strip()

# # #         # Convert supported language aliases
# # #         text = self.aliases.get(text, text)

# # #         # Remove polite/wake prefixes
# # #         changed = True
# # #         while changed:
# # #             changed = False
# # #             for prefix in self.polite_prefixes:
# # #                 if text.startswith(prefix):
# # #                     text = text[len(prefix):].strip()
# # #                     changed = True
# # #                     break

# # #         return text

# # #     def process(self, text: str) -> CommandResult:
# # #         """Identify intent and extract its target."""
# # #         command = self.normalize(text)

# # #         if not command:
# # #             return CommandResult(
# # #                 "unknown",
# # #                 message="No command was recognized."
# # #             )

# # #         # Exact commands first
# # #         exact_commands = {
# # #             "stop": ("pause_assistant", None),
# # #             "pause": ("pause_assistant", None),
# # #             "pause listening": ("pause_assistant", None),
# # #             "resume": ("resume_assistant", None),
# # #             "start listening": ("resume_assistant", None),
# # #             "start": ("resume_assistant", None),
# # #             "mute voice": ("mute_voice", None),
# # #             "mute assistant voice": ("mute_voice", None),
# # #             "unmute voice": ("unmute_voice", None),
# # #             "enable voice": ("unmute_voice", None),
# # #             "stop speaking": ("stop_speaking", None),
# # #             "stop voice": ("stop_speaking", None),
# # #             "silence": ("stop_speaking", None),
# # #             "what time is it": ("tell_time", None),
# # #             "tell me the time": ("tell_time", None),
# # #             "time": ("tell_time", None),
# # #             "what is todays date": ("tell_date", None),
# # #             "what is today's date": ("tell_date", None),
# # #             "tell me the date": ("tell_date", None),
# # #             "date": ("tell_date", None),
# # #             "capture this point": ("capture_point", None),
# # #             "save this point": ("capture_point", None),
# # #             "save this note": ("capture_point", None),
# # #         }

# # #         if command in exact_commands:
# # #             intent, target = exact_commands[command]
# # #             return self._result(command, intent, target)

# # #         # Speech rate: "set speech rate 180"
# # #         match = re.fullmatch(
# # #             r"(?:set|change)\s+(?:speech\s+)?rate\s+(\d+)",
# # #             command
# # #         )
# # #         if match:
# # #             rate = int(match.group(1))
# # #             if 80 <= rate <= 250:
# # #                 return self._result(command, "set_speech_rate", str(rate))

# # #             return CommandResult(
# # #                 "invalid_speech_rate",
# # #                 target=str(rate),
# # #                 message="Speech rate must be between 80 and 250."
# # #             )

# # #         # Open a named folder
# # #         match = re.fullmatch(
# # #             r"(?:open|find|search for|locate)\s+"
# # #             r"(?:the\s+)?(.+?)\s+folder",
# # #             command
# # #         )
# # #         if match:
# # #             return self._result(
# # #                 command, "open_folder", match.group(1).strip()
# # #             )

# # #         # Explicit folder command
# # #         match = re.fullmatch(r"open folder\s+(.+)", command)
# # #         if match:
# # #             return self._result(
# # #                 command, "open_folder", match.group(1).strip()
# # #             )

# # #         # Search for files
# # #         match = re.fullmatch(
# # #             r"(?:find|search for|locate|search)\s+"
# # #             r"(?:my\s+)?(?:the\s+)?(?:file\s+)?(.+)",
# # #             command
# # #         )
# # #         if match:
# # #             target = match.group(1).strip()

# # #             # Don't treat a folder request as a file request
# # #             if target and not target.endswith("folder"):
# # #                 return self._result(command, "search_file", target)

# # #         # Close an application
# # #         match = re.fullmatch(
# # #             r"(?:close|quit|exit)\s+(?:the\s+)?(.+)",
# # #             command
# # #         )
# # #         if match:
# # #             return self._result(
# # #                 command, "close_application", match.group(1).strip()
# # #             )

# # #         # Convert PDF to Word
# # #         match = re.fullmatch(
# # #             r"convert\s+(.+?)\s+(?:pdf\s+)?to\s+(?:word|docx)",
# # #             command
# # #         )
# # #         if match:
# # #             return self._result(
# # #                 command, "convert_pdf", match.group(1).strip()
# # #             )

# # #         # Explain notes / teach a topic
# # #         match = re.fullmatch(
# # #             r"(?:explain|teach me|teach|describe)\s+(.+)",
# # #             command
# # #         )
# # #         if match:
# # #             return self._result(
# # #                 command, "explain_notes", match.group(1).strip()
# # #             )

# # #         # Open or launch an application or website
# # #         match = re.fullmatch(
# # #             r"(?:open|launch|start)\s+(?:the\s+)?(.+)",
# # #             command
# # #         )
# # #         if match:
# # #             return self._result(
# # #                 command, "open_application", match.group(1).strip()
# # #             )

# # #         logging.warning("Unrecognized command: %s", command)
# # #         return CommandResult(
# # #             "unknown",
# # #             message="Sorry, I don't understand that command yet."
# # #         )

# # #     def _result(self, command, intent, target=None):
# # #         self.last_intent = intent
# # #         logging.info(
# # #             "Command='%s', intent='%s', target='%s'",
# # #             command, intent, target
# # #         )
# # #         return CommandResult(
# # #             intent=intent,
# # #             target=target,
# # #             message=f"Recognized intent: {intent}"
# # #         )


# # # if __name__ == "__main__":
# # #     processor = CommandProcessor()

# # #     print("Command Processing Test")
# # #     print("Type 'exit' to close.")

# # #     while True:
# # #         user_text = input("\nEnter command: ").strip()

# # #         if user_text.lower() == "exit":
# # #             break

# # #         result = processor.process(user_text)
# # #         print("Intent:", result.intent)
# # #         print("Target:", result.target)
# # #         print("Message:", result.message)


# # import re


# # class CommandProcessor:
# #     """Identify the user's intent and extract command details."""

# #     PATTERNS = [
# #         # English commands
# #         (r"^(?:please\s+)?(?:open|launch|start)\s+(.+)$",
# #          "open_application"),

# #         (r"^(?:find|locate|search(?:\s+for)?)\s+"
# #          r"(?:my\s+)?(?:file\s+)?(.+)$",
# #          "search_file"),

# #         (r"^(?:please\s+)?convert\s+(.+?)\s+"
# #          r"(?:pdf\s+)?to\s+(?:word|docx)$",
# #          "convert_pdf"),

# #         (r"^(?:catch this point|save this point)$",
# #          "capture_point"),

# #         (r"^(?:explain|teach me)\s+(.+)$",
# #          "explain_notes"),

# #         (r"^(?:what time is it|tell me the time|time)$",
# #          "tell_time"),

# #         (r"^(?:what is todays date|today's date|"
# #          r"what date is it|tell me the date|date)$",
# #          "tell_date"),

# #         (r"^(?:stop listening|exit assistant|"
# #          r"quit assistant|shutdown assistant)$",
# #          "exit_assistant"),

# #         # Hindi and Marathi commands
# #         (r"^(?:खोलो|चालू करो|उघड|सुरू कर)\s+(.+)$",
# #          "open_application"),

# #         (r"^(?:ढूंढो|खोजो|शोध|शोधा)\s+(.+)$",
# #          "search_file"),

# #         (r"^(?:इस पॉइंट को सेव करो|हा मुद्दा सेव कर)$",
# #          "capture_point"),
# #     ]

# #     @staticmethod
# #     def normalize(text):
# #         text = text.lower().strip()
# #         text = re.sub(r"[,.!?]", "", text)
# #         text = re.sub(r"\s+", " ", text)
# #         return text

# #     def process(self, recognized_text):

# #         if not recognized_text or not recognized_text.strip():
# #             return {
# #                 "success": False,
# #                 "intent": "unknown",
# #                 "target": None,
# #                 "message": "Please say a command."
# #             }

# #         text = self.normalize(recognized_text)

# #         for pattern, intent in self.PATTERNS:
# #             match = re.match(pattern, text, flags=re.IGNORECASE)

# #             if match:
# #                 target = match.group(1).strip() if match.groups() else None

# #                 if target:
# #                     target = re.sub(
# #                         r"^(?:the|a|an|my)\s+",
# #                         "",
# #                         target,
# #                         flags=re.IGNORECASE
# #                     )

# #                 return {
# #                     "success": True,
# #                     "intent": intent,
# #                     "target": target,
# #                     "original_text": recognized_text,
# #                     "message": f"Command identified: {intent}"
# #                 }

# #         return {
# #             "success": False,
# #             "intent": "unknown",
# #             "target": None,
# #             "original_text": recognized_text,
# #             "message": "Command not recognized."
# #         }


import re


class CommandProcessor:
    """Convert recognized speech into structured commands."""

    WAKE_PREFIXES = (
        "hey voicesmart ",
        "hey voice smart ",
        "hi voicesmart ",
        "hello voicesmart ",
        "voicesmart ",
        "voice smart ",
        "please ",
        "can you ",
        "could you ",
    )

    ALIASES = {
        # Hindi / Marathi / Hinglish
        "calculator kholo": "open calculator",
        "calculator khol": "open calculator",
        "notepad kholo": "open notepad",
        "notepad khol": "open notepad",
        "calculator ughada": "open calculator",
        "notepad ughada": "open notepad",
        "calculator band karo": "close calculator",
        "notepad band karo": "close notepad",
        "calculator band kara": "close calculator",
        "awaaz band karo": "mute voice",
        "bolna band karo": "stop speaking",
        "dobara shuru karo": "resume",
        "punha suru kara": "resume",
        "ha mudda save kar": "capture this point",
        "हा मुद्दा सेव कर": "capture this point",
        "हा मुद्दा जतन करा": "capture this point",
        "ये पॉइंट सेव करो": "capture this point",
        "कैलकुलेटर खोलो": "open calculator",
        "नोटपैड खोलो": "open notepad",
        "कैलकुलेटर बंद करो": "close calculator",
        "नोटपैड बंद करो": "close notepad",
        "आवाज बंद करो": "mute voice",
        "फिर से शुरू करो": "resume",
        "open chat gpt": "open chatgpt",
        "open chatgpt": "open chatgpt",
        "open chat gee pee tee": "open chatgpt",
    }

    EXACT_COMMANDS = {
        "stop": "pause_assistant",
        "pause": "pause_assistant",
        "pause listening": "pause_assistant",
        "stop assistant listening": "pause_assistant",

        "start": "resume_assistant",
        "resume": "resume_assistant",
        "start listening": "resume_assistant",
        "resume assistant": "resume_assistant",

        "mute voice": "mute_voice",
        "mute assistant voice": "mute_voice",
        "unmute voice": "unmute_voice",
        "unmute assistant voice": "unmute_voice",
        "enable voice": "unmute_voice",
        "stop speaking": "stop_speaking",
        "stop voice": "stop_speaking",
        "silence": "stop_speaking",

        "what time is it": "tell_time",
        "tell me the time": "tell_time",
        "time": "tell_time",

        "what is todays date": "tell_date",
        "today date": "tell_date",
        "what date is it": "tell_date",
        "tell me the date": "tell_date",
        "date": "tell_date",

        "catch this point": "capture_point",
        "save this point": "capture_point",
        "capture this point": "capture_point",
        "save this note": "capture_point",

        "stop listening": "exit_assistant",
        "stop listening completely": "exit_assistant",
        "stop assistant": "exit_assistant",
        "exit assistant": "exit_assistant",
        "quit assistant": "exit_assistant",
        "shutdown assistant": "exit_assistant",
    }

    def normalize(self, text):
        if not isinstance(text, str):
            return ""

        text = text.lower().strip()
        text = re.sub(r"['!?;,:]", "", text)
        text = re.sub(r"\s+", " ", text).strip().rstrip(".")

        changed = True

        while changed:
            changed = False

            for prefix in self.WAKE_PREFIXES:
                if text.startswith(prefix):
                    text = text[len(prefix):].strip()
                    changed = True
                    break

        return self.ALIASES.get(text, text)

    @staticmethod
    def clean_target(target):
        if target is None:
            return None

        target = target.strip().strip('"\' ')
        target = re.sub(r"^(?:the|a|an|my)\s+", "", target)

        return target or None

    @staticmethod
    def make_result(command, intent, target=None, **extra):
        result = {
            "success": True,
            "intent": intent,
            "target": target,
            "original_text": command,
            "message": f"Command identified: {intent}",
        }

        result.update(extra)
        return result

    def process(self, recognized_text):

        if not isinstance(recognized_text, str):
            recognized_text = ""

        if not recognized_text.strip():
            return {
                "success": False,
                "intent": "unknown",
                "target": None,
                "message": "Please say a command.",
            }

        command = self.normalize(recognized_text)

        if not command:
            return {
                "success": False,
                "intent": "unknown",
                "target": None,
                "message": "Please say a command.",
            }

        # 1. Exact commands
        if command in self.EXACT_COMMANDS:
            return self.make_result(
                recognized_text,
                self.EXACT_COMMANDS[command]
            )

        # 2. Speech rate
        match = re.fullmatch(
            r"(?:set|change)\s+(?:the\s+)?(?:speech\s+)?rate\s+(\d+)",
            command
        )

        if match:
            rate = int(match.group(1))

            if 80 <= rate <= 250:
                return self.make_result(
                    recognized_text,
                    "set_speech_rate",
                    str(rate)
                )

            return {
                "success": True,
                "intent": "invalid_speech_rate",
                "target": str(rate),
                "message": "Speech rate must be between 80 and 250.",
            }

        # 3. Configured projects
        match = re.fullmatch(
            r"open\s+(?:my\s+)?"
            r"(django project|voicesmartassistant|voice smart assistant)"
            r"(?:\s+project)?"
            r"(?:\s+in\s+(vs code|visual studio code|notepad))?",
            command
        )

        if match:
            target = match.group(1)

            if target == "voice smart assistant":
                target = "voicesmartassistant"

            editor = match.group(2)

            if editor == "visual studio code":
                editor = "vs code"

            return self.make_result(
                recognized_text,
                "open_configured_path",
                target,
                editor=editor
            )

        # 4. Open a folder
        match = re.fullmatch(
            r"(?:open|find|search(?:\s+for)?|locate)\s+"
            r"(?:my\s+|the\s+)?(.+?)\s+folder",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "open_folder",
                self.clean_target(match.group(1))
            )

        match = re.fullmatch(
            r"(?:open|find|search(?:\s+for)?|locate)\s+"
            r"(?:my\s+|the\s+)?folder\s+(.+)",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "open_folder",
                self.clean_target(match.group(1))
            )

        if command in ("open folder", "find folder", "search folder"):
            return self.make_result(
                recognized_text, "open_folder", None
            )

        # 5. Open a file
        match = re.fullmatch(
            r"open\s+(?:the\s+)?file\s+(.+)",
            command
        )

        if match:
            return self.make_result(
                recognized_text,

                
                "open_file",
                self.clean_target(match.group(1))
            )

        # 6. Search for files
        match = re.fullmatch(
            r"(?:find|search(?:\s+for)?|locate)\s+"
            r"(?:(?:my|the)\s+)?"
            r"(?:(?:file|folder)\s+)?"
            r"(.+?)",
            command
        )

        if match:
            search_target = self.clean_target(match.group(1)).strip()

            # Reject incomplete search commands.
            if search_target in ("", "for", "file", "files", "folder", "folders"):
                return {
                    "success": False,
                    "intent": None,
                    "target": None,
                    "message": "Please tell me the file name you want to search for.",
                }

            # Remove unnecessary trailing words.
            search_target = re.sub(
                r"\s+(?:file|files)$",
                "",
                search_target,
                flags=re.IGNORECASE
            ).strip()

            if search_target.lower() in ("", "for"):
                return {
                    "success": False,
                    "intent": None,
                    "target": None,
                    "message": "Please tell me the file name you want to search for.",
                }

            return self.make_result(
                recognized_text,
                "search_file",
                search_target
            )

        # Close a folder - keep separate from application closing
        match = re.fullmatch(
            r"(?:close|shut)\s+(?:the\s+)?(.+?)\s+folder",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "close_folder",
                self.clean_target(match.group(1))
            )

        # Close an application
        match = re.fullmatch(
            r"(?:close|quit|exit|turn off)\s+"
            r"(?:(?:the\s+)?application\s+)?(.+)",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "close_application",
                self.clean_target(match.group(1))
            )

        # 8. Convert PDF to Word
        if re.fullmatch(
            r"convert\s+(?:the\s+)?pdf\s+to\s+(?:word|docx)",
            command
        ):
            return self.make_result(
                recognized_text, "convert_pdf", None
            )

        match = re.fullmatch(
            r"convert\s+(?:my\s+|the\s+)?(.+?)\s+"
            r"(?:pdf\s+)?to\s+(?:word|docx)",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "convert_pdf",
                self.clean_target(match.group(1))
            )

        # 9. Explain a topic
        match = re.fullmatch(
            r"(?:explain|teach me|teach|describe)\s+(.+)",
            command
        )

        if match:
            return self.make_result(
                recognized_text,
                "explain_notes",
                self.clean_target(match.group(1))
            )

        
        # 10. Open a website
        match = re.fullmatch(
            r"(?:open|launch|start)\s+(?:the\s+)?(.+)",
            command
        )

        if match:
            target = self.clean_target(match.group(1))

            website_aliases = {
                "google": "google",
                "youtube": "youtube",
                "gmail": "gmail",
                "github": "github",
                "chat gpt": "chatgpt",
                "chatgpt": "chatgpt",
            }

            if target in website_aliases:
                return self.make_result(
                    recognized_text,
                    "open_website",
                    website_aliases[target]
                )

            return self.make_result(
                recognized_text,
                "open_application",
                target
            )
                # Unknown command fallback
        return {
            "success": False,
            "intent": "unknown",
            "target": None,
            "message": "I don't understand that command.",
        }