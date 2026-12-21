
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
        # English ASR variations for Notepad
        "open mode pad": "open notepad",
        "open north pad": "open notepad",
        "close mode pad": "close notepad",
        "close north pad": "close notepad",
        # Additional English ASR variations for Notepad
        "open node bar": "open notepad",
        "open node pair": "open notepad",
        "close node bar": "close notepad",
        "open node pair": "open notepad",
        "open node bed": "open notepad",
        "open mode bed": "open notepad",
        "open not bad": "open notepad",
        "close node bar": "close notepad",
        "close node pair": "close notepad",
	    "close node bed": "close notepad",
        "close mode bed": "close notepad",
        "close node bed": "close notepad",
        "close not bad": "close notepad",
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
        # Website commands - English
        "open chat gpt": "open chatgpt",
        "open chatgpt": "open chatgpt",
        "open chat gee pee tee": "open chatgpt",

        # Website commands - Hindi / Marathi
        "youtube kholo": "open youtube",
        "youtube khol": "open youtube",
        "youtube kholna": "open youtube",
        "youtube ughad": "open youtube",
        "youtube ughada": "open youtube",

        "google kholo": "open google",
        "google khol": "open google",
        "google kholna": "open google",
        "google ughad": "open google",
        "google ughada": "open google",
         # Devanagari Hindi / Marathi website commands
        "यूट्यूब खोलो": "open youtube",
        "युतुबे खोलो": "open youtube",
        "यूट्यूब उघड": "open youtube",

        "गूगल खोलो": "open google",
        "गूगल उघड": "open google",
        # Devanagari Hindi / Marathi website close commands
        "यूट्यूब बंद करो": "close youtube",
        "युतुबे बंद करो": "close youtube",
        "यूट्यूब बंद करा": "close youtube",
        "यु ट्युब बंद करो": "close youtube",
        # YouTube Hindi / Marathi ASR variations
        "युतुबे बंद कर": "close youtube",
        "यूट्यूब बंद कर": "close youtube",
        "यूट्यूब बंद करा": "close youtube",

        "गूगल बंद करो": "close google",
        "गुगल बंद करो": "close google",
        "गूगल बंद करा": "close google",
        "गूगल बंद कर": "close google",

        # Devanagari Hindi / Marathi application commands
        "कैलकुलेटर खोलो": "open calculator",
        "कैलकुलेटर उघड": "open calculator",
        "नोटपैड खोलो": "open notepad",
        "नोटपैड उघड": "open notepad",

        "कैलकुलेटर बंद करो": "close calculator",
        "कैलकुलेटर बंद करा": "close calculator",
        "नोटपैड बंद करो": "close notepad",
        "नोटपैड बंद करा": "close notepad",
        # Notepad Hindi / Marathi ASR variations
        "नोट पैड़ खोलो": "open notepad",
        "नोट पैड खोलो": "open notepad",
        "नोट पॅड खोलो": "open notepad",

        "नोट पैड़ बंद करो": "close notepad",
        "नोट पैड बंद करो": "close notepad",
        "नोट पॅड बंद करो": "close notepad",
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

        # 10. Direct website names
        direct_websites = {
            "youtube": "youtube",
            "google": "google",
            "gmail": "gmail",
            "github": "github",
            "chatgpt": "chatgpt",
            "chat gpt": "chatgpt",
        }

        if command in direct_websites:
            return self.make_result(
                recognized_text,
                "open_website",
                direct_websites[command]
            )


        # 11. Open a website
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