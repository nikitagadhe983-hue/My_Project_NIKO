from pathlib import Path

import numpy as np
import sherpa_onnx
from faster_whisper import WhisperModel
from modules.desktop_automation import DesktopAutomation
from difflib import SequenceMatcher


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
        self.desktop = DesktopAutomation()
        self.approved_targets = {
            **self.desktop.applications,
            **self.desktop.websites,
        }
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


    @staticmethod
    def _clean_command_text(text):
        import unicodedata

        text = str(text or "").lower().strip()

        cleaned = "".join(
            char if (
                char.isspace()
                or unicodedata.category(char)[0] in ("L", "M", "N")
            ) else " "
            for char in text
        )

        return " ".join(cleaned.split())


    def _resolve_command(self, text):
        text = self._clean_command_text(text)

        if not text:
            return None

        open_actions = (
            "open", "launch", "start",
            "खोलो", "खोल", "ओपन", "शुरू करो",
            "उघड", "उघडा", "उघडून",
        )

        close_actions = (
            "close", "quit", "exit",
            "turn off", "बंद करो", "बंद कर",
            "क्लोज", "बंद करा", "बंद करणे",
        )

        action = None

        if any(word in text for word in open_actions):
            action = "open"

        if any(word in text for word in close_actions):
            if action is None or any(
                word in text for word in close_actions
            ):
                action = "close"

        if action is None:
            return None

        matched_targets = []

        for target, aliases in self.desktop.target_aliases.items():
            if target not in self.approved_targets:
                continue

            for alias in aliases:
                alias = self._clean_command_text(alias)

                if not alias:
                    continue

                if alias in text:
                    matched_targets.append((len(alias), target))
                    break
	        # Fuzzy fallback for small speech recognition errors.
        if not matched_targets:
            words = text.split()

            for target, aliases in self.desktop.target_aliases.items():
                if target not in self.approved_targets:
                    continue

                for alias in aliases:
                    alias = self._clean_command_text(alias)
                    alias_compact = alias.replace(" ", "")

                    if len(alias_compact) < 5:
                        continue

                    for start in range(len(words)):
                        for size in range(1, 4):
                            phrase = words[start:start + size]

                            if not phrase:
                                continue

                            spoken = "".join(phrase)

                            if abs(len(spoken) - len(alias_compact)) > 1:
                                continue

                            similarity = SequenceMatcher(
                                None,
                                spoken,
                                alias_compact
                            ).ratio()

                            if similarity >= 0.82:
                                matched_targets.append(
                                    (len(alias_compact), target)
                                )
                                break

                        if matched_targets:
                            break

                    if matched_targets:
                        break

                if matched_targets:
                    break

        if not matched_targets:
            return None

        matched_targets.sort(reverse=True)
        target = matched_targets[0][1]

        return f"{action} {target}"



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

        print(
            f"[ASR AUDIO] Duration: {duration:.2f}s | "
            f"RMS: {rms:.4f} | Peak: {peak:.4f}",
            flush=True,
        )

        if duration < 0.35 or rms < 0.008 or peak < 0.025:
            return ""

        segments, info = self.whisper.transcribe(
            samples,
            beam_size=1,
            best_of=1,
            language=None,
            vad_filter=False,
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

        open_actions = (
            "open", "launch", "start",
            "खोलो", "खोल", "ओपन",
            "उघड", "उघडा",
        )

        close_actions = (
            "close", "quit", "exit",
            "turn off", "बंद करो", "बंद कर",
            "क्लोज", "बंद करा",
        )

        command_text = self._clean_command_text(whisper_text)

        has_command_action = any(
            action in command_text
            for action in open_actions + close_actions
        )

        # Compare multiple recognition engines when necessary.
        compare_models = (
            language in ("hi", "mr")
            or probability < 0.65
            or has_devanagari
            or has_command_action
        )

        if not compare_models:
            return whisper_text

        english_text = ""
        hindi_text = ""
        marathi_text = ""

        # English retry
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

        # Hindi and Marathi recognition
        hindi_text = self._indic_transcribe(
            self.hindi, samples
        )

        marathi_text = self._indic_transcribe(
            self.marathi, samples
        )

        print(
            f"[NIKO ASR TEST] English: {english_text!r}",
            flush=True,
        )
        print(
            f"[NIKO ASR TEST] Hindi: {hindi_text!r}",
            flush=True,
        )
        print(
            f"[NIKO ASR TEST] Marathi: {marathi_text!r}",
            flush=True,
        )

        # Prefer the language-specific engine first.
        if language == "hi":
            candidates = [
                hindi_text,
                marathi_text,
                whisper_text,
                english_text,
            ]
        elif language == "mr":
            candidates = [
                marathi_text,
                hindi_text,
                whisper_text,
                english_text,
            ]
        else:
            candidates = [
                whisper_text,
                english_text,
                hindi_text,
                marathi_text,
            ]

        # Resolve commands using the common approved-target system.
        for candidate in candidates:
            command = self._resolve_command(candidate)

            if command:
                print(
                    f"[NIKO ASR] Selected: {candidate!r}",
                    flush=True,
                )
                print(
                    f"[NIKO ASR] Normalized command: {command!r}",
                    flush=True,
                )
                return command

        # Preserve ordinary Hindi and Marathi speech.
        if has_devanagari:
            if language == "mr" and marathi_text:
                return marathi_text

            if language == "hi" and hindi_text:
                return hindi_text

            return hindi_text or marathi_text or whisper_text

        # Preserve ordinary English speech.
        return english_text or whisper_text
