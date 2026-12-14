
import json
import os
from pathlib import Path

import vosk


class WakeWordDetector:
    """Offline Vosk-based detector for the NIKO wake phrase."""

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
            self.model, 16000
        )

    def process_audio(self, audio_data):
        """Process 16 kHz, 16-bit mono microphone audio."""
        if not self.recognizer.AcceptWaveform(audio_data):
            return False

        try:
            result = json.loads(self.recognizer.Result())
            text = result.get("text", "").lower().strip()

            print(f"[WAKE WORD] Heard: {text}", flush=True)

            return "niko" in text or "nico" in text or "nikko" in text

        except (ValueError, TypeError):
            return False

    def reset(self):
        self.recognizer.Reset()
