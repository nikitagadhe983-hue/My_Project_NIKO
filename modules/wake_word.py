
import json
import re
from pathlib import Path

import vosk


class WakeWordDetector:
    """Confidence-checked offline wake phrase detector for NIKO."""

    WAKE_PHRASES = ("hey niko",)
    MIN_WORD_CONFIDENCE = 0.75

    def __init__(self, model_path=None):
        if model_path is None:
            project_root = Path(__file__).resolve().parent.parent
            model_path = (
                project_root
                / "models"
                / "vosk-model-small-en-us-0.15"
            )

        model_path = Path(model_path)

        if not model_path.is_dir():
            raise FileNotFoundError(
                f"Vosk model not found: {model_path}"
            )

        vosk.SetLogLevel(-1)
        self.model = vosk.Model(str(model_path))

        self.recognizer = vosk.KaldiRecognizer(
            self.model,
            16000,
        )

        self.recognizer.SetWords(True)

    
    def process_audio(self, audio_data):
        if not self.recognizer.AcceptWaveform(audio_data):
            return False

        try:
            result = json.loads(self.recognizer.Result())

            text = result.get("text", "").lower().strip()
            text = re.sub(r"[^a-z ]", "", text)
            text = " ".join(text.split())

            # Accept common Vosk spellings of Niko.
            accepted_phrases = (
                "hey niko",
                "hey nico",
                "hey nikko",
                "hey nicole",
            )

            if not any(text.startswith(phrase) for phrase in accepted_phrases):
                return False

            words = result.get("result", [])

            if len(words) < 2:
                return False

            recognized_words = [
                word.get("word", "") for word in words[:2]
            ]

            if recognized_words[0] != "hey":
                return False

            if recognized_words[1] not in ("niko", "nico", "nikko", "nicole"):
                return False

            confidences = [
                word.get("conf", 0) for word in words[:2]
            ]

            if min(confidences) < 0.35:
                return False

            return True


        except (ValueError, TypeError, KeyError):
            return False

    def reset(self):
        self.recognizer.Reset()        
