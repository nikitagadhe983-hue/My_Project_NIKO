
import os
import queue
import threading

class VoiceFeedback:
    """Thread-safe Windows voice feedback using a dedicated SAPI5 thread."""

    def __init__(self, rate=175, muted=False):
        self._rate = self._validate_rate(rate)
        self._muted = bool(muted)

        self._queue = queue.Queue()
        self._ready = threading.Event()
        self._closed = False
        self._engine = None
        self._engine_error = None

        self._lock = threading.RLock()

        self._worker = threading.Thread(
            target=self._speech_worker,
            name="NIKO-TTS",
            daemon=True
        )
        self._worker.start()

        if not self._ready.wait(timeout=15):
            raise RuntimeError("NIKO speech engine initialization timed out.")

        if self._engine_error is not None:
            raise RuntimeError(
                f"NIKO speech engine initialization failed: {self._engine_error}"
            )

    @staticmethod
    def _validate_rate(rate):
        try:
            rate = int(rate)
        except (TypeError, ValueError):
            raise ValueError("Speech rate must be a number.")

        if not 80 <= rate <= 250:
            raise ValueError("Speech rate must be between 80 and 250.")

        return rate


    def _speech_worker(self):
        """Create a fresh SAPI5 engine for every speech request."""
        pythoncom = None

        try:
            if os.name == "nt":
                import pythoncom
                pythoncom.CoInitialize()

            self._ready.set()

            while True:
                task = self._queue.get()

                if task is None:
                    break

                action, value, completed, result = task

                try:
                    if action == "speak":
                        engine = pyttsx3.init(
                            driverName="sapi5" if os.name == "nt" else None
                        )
                        self._engine = engine

                        engine.setProperty("rate", self._rate)
                        engine.setProperty("volume", 1.0)
                        engine.say(value)
                        engine.runAndWait()
                        engine.stop()

                        self._engine = None
                        del engine

                        result["success"] = True

                    elif action == "rate":
                        self._rate = value
                        result["success"] = True

                    elif action == "stop":
                        if self._engine is not None:
                            self._engine.stop()
                        result["success"] = True

                except Exception as error:
                    self._engine = None
                    print(f"Voice feedback error: {error}", flush=True)
                    result["success"] = False

                finally:
                    if completed is not None:
                        completed.set()

        except Exception as error:
            self._engine_error = error
            print(f"Voice feedback worker error: {error}", flush=True)
            self._ready.set()

        finally:
            if self._engine is not None:
                try:
                    self._engine.stop()
                except Exception:
                    pass
                self._engine = None

            if pythoncom is not None:
                pythoncom.CoUninitialize()


    @property
    def muted(self):
        with self._lock:
            return self._muted

    def _submit(self, action, value=None):
        if self._closed or self._engine_error is not None:
            return False

        completed = threading.Event()
        result = {"success": False}

        self._queue.put((action, value, completed, result))

        if not completed.wait(timeout=60):
            print("[TTS] Speech operation timed out.", flush=True)
            return False

        return result["success"]

    def speak(self, message):
        message = str(message).strip()

        if not message:
            return False

        with self._lock:
            if self._muted or self._closed:
                return False

        print(f"[TTS] Speaking: {message}", flush=True)

        success = self._submit("speak", message)

        if success:
            print("[TTS] Speech completed.", flush=True)

        return success

    def set_rate(self, rate):
        rate = self._validate_rate(rate)

        if self._submit("rate", rate):
            self._rate = rate
            return True

        return False

    def stop(self):
        return self._submit("stop")

    def mute(self):
        with self._lock:
            self._muted = True

        self.stop()

    def unmute(self):
        with self._lock:
            self._muted = False

    def close(self):
        if self._closed:
            return

        self._closed = True
        self._queue.put(None)

        if threading.current_thread() != self._worker:
            self._worker.join(timeout=10)
