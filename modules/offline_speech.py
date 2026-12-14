from pathlib import Path

import numpy as np
import sherpa_onnx
from faster_whisper import WhisperModel


class OfflineSpeechRecognizer:
    SAMPLE_RATE = 16000

    HINDI_MARKERS = (
        "मुझे", "मेरा", "मेरी", "खोलो",
        "खोलना", "करो", "बताओ", "ढूँढो",
        "बंद करो", "शुरू करो", "है",
    )

    MARATHI_MARKERS = (
        "मला", "माझा", "माझी", "माझे",
        "उघड", "उघडून", "द्या", "दे",
        "करा", "शोधा", "बंद करा", "सुरू करा",
    )

    def __init__(self):
        root = Path(__file__).resolve().parents[1]
        model_dir = root / "models" / "indicconformer"

        hindi_path = model_dir / "hi" / "model.int8.onnx"
        marathi_path = model_dir / "mr" / "model.int8.onnx"
        tokens_path = model_dir / "tokens.txt"

        for path in (hindi_path, marathi_path, tokens_path):
            if not path.is_file():
                raise FileNotFoundError(f"Missing model: {path}")

        print("Loading NIKO English model...")
        self.whisper = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8",
        )

        print("Loading Hindi model...")
        self.hindi = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(
            model=str(hindi_path),
            tokens=str(tokens_path),
            num_threads=2,
            decoding_method="greedy_search",
        )

        print("Loading Marathi model...")
        self.marathi = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(
            model=str(marathi_path),
            tokens=str(tokens_path),
            num_threads=2,
            decoding_method="greedy_search",
        )

        print("NIKO offline speech engines are ready!")

    def _indic_transcribe(self, recognizer, samples):
        stream = recognizer.create_stream()
        stream.accept_waveform(self.SAMPLE_RATE, samples)
        recognizer.decode_stream(stream)
        return stream.result.text.strip()

    @staticmethod
    def _score(text, markers):
        return sum(1 for word in markers if word in text.lower())

    
    def transcribe(self, audio_data):
        raw_audio = audio_data.get_raw_data(
            convert_rate=self.SAMPLE_RATE,
            convert_width=2,
        )

        samples = (
            np.frombuffer(raw_audio, dtype=np.int16)
            .astype(np.float32) / 32768.0
        )

        if samples.size == 0:
            return ""

        peak = float(np.max(np.abs(samples)))
        rms = float(np.sqrt(np.mean(samples ** 2)))
        duration = samples.size / self.SAMPLE_RATE

        if duration < 0.35 or rms < 0.008 or peak < 0.025:
            return ""

        segments, info = self.whisper.transcribe(
            samples,
            beam_size=1,
            best_of=1,
            language=None,
            vad_filter=True,
            condition_on_previous_text=False,
        )

        whisper_text = " ".join(
            segment.text.strip() for segment in segments
        ).strip()

        language = info.language
        probability = info.language_probability

        print(
            f"[NIKO ASR] Text: {whisper_text!r} | "
            f"Language: {language} | "
            f"Confidence: {probability:.2f}",
            flush=True,
        )

        if not whisper_text:
            return ""

        normalized = whisper_text.lower()

        wake_aliases = (
            "niko", "nico", "nikko",
            "निको", "निक्को", "ニコ",
        )

        if any(alias in normalized for alias in wake_aliases):
            return "hey niko"

        has_devanagari = any(
            "\u0900" <= char <= "\u097F"
            for char in whisper_text
        )

        # Hindi and Marathi: use IndicConformer when
        # Whisper has recognized Devanagari script.
        if has_devanagari:
            if language == "mr":
                return self._indic_transcribe(self.marathi, samples)

            if language == "hi":
                return self._indic_transcribe(self.hindi, samples)

            hindi_score = self._score(
                whisper_text, self.HINDI_MARKERS
            )
            marathi_score = self._score(
                whisper_text, self.MARATHI_MARKERS
            )

            if marathi_score > hindi_score:
                return self._indic_transcribe(self.marathi, samples)

            return self._indic_transcribe(self.hindi, samples)

        # English: accept English text even if Whisper
        # incorrectly identifies its language as Hindi or Thai.
        if language == "en":
            return whisper_text

        # Retry unsupported/incorrect language detections as English.
        english_segments, _ = self.whisper.transcribe(
            samples,
            beam_size=1,
            best_of=1,
            language="en",
            vad_filter=True,
            condition_on_previous_text=False,
        )

        english_text = " ".join(
            segment.text.strip() for segment in english_segments
        ).strip()

        if english_text:
            print(
                f"[NIKO ASR] English retry: {english_text!r}",
                flush=True,
            )
            return english_text

        return whisper_text
