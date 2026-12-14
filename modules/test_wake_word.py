
# import pyaudio
# import audioop
# from modules.wake_word import WakeWordDetector

# detector = WakeWordDetector()

# p = pyaudio.PyAudio()

# RATE = 44100
# TARGET_RATE = 16000
# CHUNK = 4096
# DEVICE_INDEX = 1

# stream = p.open(
#     format=pyaudio.paInt16,
#     channels=1,
#     rate=RATE,
#     input=True,
#     input_device_index=DEVICE_INDEX,
#     frames_per_buffer=CHUNK,
# )

# print("NIKO wake-word test started.")
# print("Say: Hey Niko")
# print("Press Ctrl+C to stop.")

# rate_state = None

# try:
#     while True:
#         audio = stream.read(CHUNK, exception_on_overflow=False)

#         converted, rate_state = audioop.ratecv(
#             audio, 2, 1, RATE, TARGET_RATE, rate_state
#         )

#         if detector.process_audio(converted):
#             print("WAKE WORD DETECTED: Hey Niko!")

# except KeyboardInterrupt:
#     print("\nMicrophone test stopped.")

# finally:
#     stream.stop_stream()
#     stream.close()
#     p.terminate()



import unittest


class TestWakeWord(unittest.TestCase):

    def test_wake_word_module_import(self):
        from modules.wake_word import WakeWordDetector

        self.assertTrue(callable(WakeWordDetector))

    def test_wake_word_detector_creation(self):
        from modules.wake_word import WakeWordDetector

        detector = WakeWordDetector()

        self.assertIsNotNone(detector)


if __name__ == "__main__":
    unittest.main()
