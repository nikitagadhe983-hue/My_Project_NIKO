
import json
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import queue 

MODEL_PATH = "models/vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000
MIC_DEVICE = 1

print("Loading Vosk model...")
model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)

print("\nVoiceSmart Offline Speech Test")
print("Speak something in English.")
print("Press Ctrl+C to stop.\n")


audio_queue = queue.Queue(maxsize=50)


def callback(indata, frames, time, status):
    if status:
        pass

    try:
        audio_queue.put_nowait(bytes(indata))
    except queue.Full:
        pass


try:
    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=4000,
        device=MIC_DEVICE,
        dtype="int16",
        channels=1,
        callback=callback
    ):
        while True:
            audio_data = audio_queue.get()

            if recognizer.AcceptWaveform(audio_data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "")

                if text:
                    print("Recognized:", text)

except KeyboardInterrupt:
    print("\nSpeech test stopped.")