import sounddevice as sd
import numpy as np
import wave
from faster_whisper import WhisperModel

MODEL_PATH = "small"
MIC_DEVICE = 1
SAMPLE_RATE = 16000
DURATION = 6

print("Loading Whisper model...")

model = WhisperModel(
    MODEL_PATH,
    device="cpu",
    compute_type="int8"
)

print("Whisper is ready!")

while True:
    command = input("\nPress Enter to record or type 'exit': ")

    if command.lower() == "exit":
        break

    print("Speak now...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC_DEVICE
    )

    sd.wait()

    with wave.open("whisper_test.wav", "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(SAMPLE_RATE)
        file.writeframes(audio.tobytes())

    print("Processing speech...")

    segments, info = model.transcribe(
        "whisper_test.wav",
        beam_size=5,
        language=None,
        vad_filter=True
    )

    print("Detected language:", info.language)
    print("Language probability:", round(info.language_probability, 2))

    for segment in segments:
        print("Recognized:", segment.text)

print("Test finished.")