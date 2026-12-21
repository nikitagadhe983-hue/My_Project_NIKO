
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

        wake_grammar = json.dumps([
            "hey niko",
            "hey nico",
            "hey nikko",

        ])

        self.recognizer = vosk.KaldiRecognizer(
            self.model,
            16000,
            wake_grammar
        )

        self.recognizer.SetWords(True)
        self.last_partial_text = ""


    def process_audio(self, audio_data):
        if not self.recognizer.AcceptWaveform(audio_data):
            try:
                partial = json.loads(
                    self.recognizer.PartialResult()
                )

                partial_text = partial.get("partial", "").strip()

                if (
                    partial_text
                    and partial_text != self.last_partial_text
                ):
                    print(
                        f"[WAKE DEBUG] Partial: {partial_text}",
                        flush=True
                    )

                    self.last_partial_text = partial_text

            except (ValueError, TypeError):
                pass

            return False

        try:
            result = json.loads(self.recognizer.Result())

            text = result.get("text", "").lower().strip()

            print(
                f"[WAKE DEBUG] Final: {text}",
                flush=True
            )

            text = re.sub(r"[^a-z ]", "", text)
            text = " ".join(text.split())

            accepted_phrases = (
                "hey niko",
                "hey nico",
                "hey nikko",
            )

            if text not in accepted_phrases:
                print(
                    "[WAKE DEBUG] Rejected: phrase mismatch",
                    flush=True
                )
                return False

            words = result.get("result", [])

            if len(words) < 2:
                return False

            recognized_words = [
                word.get("word", "") for word in words[:2]
            ]

            if recognized_words[0] != "hey":
                return False

            if recognized_words[1] not in (
                "niko", "nico", "nikko"
            ):
                print(
                    "[WAKE DEBUG] Rejected: invalid wake name",
                    flush=True
                )
                return False

            confidences = [
                word.get("conf", 0) for word in words[:2]
            ]
            print(
                f"[WAKE DEBUG] Word details: {words}",
                flush=True
            )

            print(
                f"[WAKE DEBUG] Word confidence: {confidences}",
                flush=True
            )
            print(
                f"[WAKE DEBUG] Minimum confidence: {min(confidences):.3f}",
                flush=True
            )

            if min(confidences) < 0.25:
                print(
                    "[WAKE DEBUG] Rejected: low confidence",
                    flush=True
                )
                return False

            return True
        except (ValueError, TypeError, KeyError):
            return False
    def reset(self):
        self.recognizer.Reset()
        self.last_partial_text = ""
