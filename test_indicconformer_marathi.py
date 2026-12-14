from pathlib import Path

import numpy as np
import sounddevice as sd
import sherpa_onnx


MODEL_PATH = Path("models/indicconformer/mr/model.int8.onnx")
TOKENS_PATH = Path("models/indicconformer/tokens.txt")

MIC_DEVICE = 1
SAMPLE_RATE = 16000
DURATION = 6

if not MODEL_PATH.is_file():
    raise FileNotFoundError(f"Marathi model not found: {MODEL_PATH}")

if not TOKENS_PATH.is_file():
    raise FileNotFoundError(f"Tokens file not found: {TOKENS_PATH}")

print("Loading Marathi IndicConformer model...")

recognizer = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(
    model=str(MODEL_PATH),
    tokens=str(TOKENS_PATH),
    num_threads=2,
    decoding_method="greedy_search",
)

print("Marathi IndicConformer is ready!")

while True:
    command = input("\nPress Enter to record or type 'exit': ")

    if command.lower() == "exit":
        break

    print("Speak now...")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE,
    )

    sd.wait()

    audio = np.asarray(audio, dtype=np.float32).reshape(-1)

    print("Processing speech...")

    stream = recognizer.create_stream()
    stream.accept_waveform(SAMPLE_RATE, audio)
    recognizer.decode_stream(stream)

    print("Recognized:", stream.result.text.strip())

print("Test finished.")