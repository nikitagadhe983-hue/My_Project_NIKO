import queue
import threading
import pyttsx3


class VoiceFeedback:
    """Manage all VoiceSmart speech output from one worker thread."""

    def __init__(self, rate=175, muted=False):

        self._queue = queue.Queue()
        self._state_lock = threading.Lock()

        self._engine = None
        self._engine_error = None

        self._rate = self._validate_rate(rate)
        self._muted = bool(muted)
        self._generation = 0

        self._ready = threading.Event()
        self._shutdown = threading.Event()

        self._worker = threading.Thread(
            target=self._worker_loop,
            name="VoiceSmart-TTS",
            daemon=True
        )

        self._worker.start()

        # Wait briefly for TTS initialization.
        if not self._ready.wait(timeout=10):
            print(
                "Voice feedback initialization is taking too long.",
                flush=True
            )

        if self._engine_error:
            print(
                f"Voice feedback unavailable: {self._engine_error}",
                flush=True
            )

    @staticmethod
    def _validate_rate(rate):

        try:
            rate = int(rate)
        except (TypeError, ValueError):
            raise ValueError("Speech rate must be a number.")

        if not 80 <= rate <= 250:
            raise ValueError(
                "Speech rate must be between 80 and 250."
            )

        return rate

    @property
    def muted(self):
        with self._state_lock:
            return self._muted

    def _worker_loop(self):
        """Initialize and operate the TTS engine in one worker thread."""

        try:
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", self._rate)

        except Exception as error:
            self._engine_error = error
            self._ready.set()
            return

        self._ready.set()

        while not self._shutdown.is_set():

            try:
                task = self._queue.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                action = task[0]

                if action == "shutdown":
                    break

                if action == "rate":
                    self._engine.setProperty(
                        "rate", task[1]
                    )
                    continue

                if action == "speak":
                    generation, message = task[1], task[2]

                    with self._state_lock:
                        valid = (
                            not self._muted
                            and generation == self._generation
                        )

                    if not valid:
                        continue

                    self._engine.say(message)
                    self._engine.runAndWait()

            except Exception as error:
                print(
                    f"Voice feedback error: {error}",
                    flush=True
                )

            finally:
                self._queue.task_done()

    def speak(self, message):
        """Add a message to the speech queue."""

        message = str(message).strip()

        if not message or self._shutdown.is_set():
            return False

        with self._state_lock:
            if self._muted:
                return False

            generation = self._generation

        if self._engine_error:
            return False

        self._queue.put(
            ("speak", generation, message)
        )

        return True

    def set_rate(self, rate):
        """Change speaking speed."""

        rate = self._validate_rate(rate)

        if self._shutdown.is_set() or self._engine_error:
            return False

        with self._state_lock:
            self._rate = rate

        self._queue.put(("rate", rate))

        return True

    def stop(self):
        """Stop current speech and invalidate pending messages."""

        with self._state_lock:
            self._generation += 1
            engine = self._engine

        if engine is not None:
            try:
                engine.stop()
            except Exception as error:
                print(
                    f"Could not stop speech: {error}",
                    flush=True
                )

    def mute(self):
        """Mute all future speech and stop current speech."""

        with self._state_lock:
            self._muted = True

        self.stop()

    def unmute(self):
        """Enable speech output again."""

        with self._state_lock:
            self._muted = False

    def close(self):
        """Shut down the speech worker cleanly."""

        if self._shutdown.is_set():
            return

        self.stop()
        self._shutdown.set()

        self._queue.put(("shutdown",))

        if threading.current_thread() != self._worker:
            self._worker.join(timeout=3)