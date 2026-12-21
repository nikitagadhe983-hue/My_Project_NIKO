# NIKO - VoiceSmart Assistant

NIKO is a Windows-based background voice assistant that listens for the wake phrase **Hey Niko** and performs supported voice commands.

## Features

- Offline wake-word detection using Vosk.
- English speech recognition using Faster-Whisper.
- Hindi and Marathi speech recognition using Sherpa-ONNX IndicConformer.
- Voice responses using pyttsx3.
- Desktop and website automation for supported commands.
- File search in Desktop, Documents and Downloads.
- Optional local AI answers using Ollama.

## Requirements

- Windows 10 or Windows 11
- Python 3.10 (64-bit recommended)
- Microphone
- Internet connection for initial model downloads and optional online services

## Installation

Open PowerShell in the project directory.

Create and activate a virtual environment:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Download speech recognition models

The model binaries are not included in this Git repository. Download them separately using the following instructions.

### 1. Vosk English wake-word model

```powershell
New-Item -ItemType Directory -Force -Path models | Out-Null

Invoke-WebRequest `
  -Uri "https://huggingface.co/rhasspy/vosk-models/resolve/main/en/vosk-model-small-en-us-0.15.zip" `
  -OutFile "models\vosk-model-small-en-us-0.15.zip"

Expand-Archive `
  -Path "models\vosk-model-small-en-us-0.15.zip" `
  -DestinationPath "models" `
  -Force
```

Expected extracted folder:

`models/vosk-model-small-en-us-0.15/`

### 2. Hindi and Marathi IndicConformer models

Create the model directories:

```powershell
New-Item -ItemType Directory -Force -Path `
  "models\indicconformer\hi", `
  "models\indicconformer\mr" | Out-Null
```

Download the Hindi model:

```powershell
Invoke-WebRequest `
  -Uri "https://huggingface.co/parismitaglobalsolutions/indicconformer-sherpa-onnx/resolve/main/hi/model.int8.onnx" `
  -OutFile "models\indicconformer\hi\model.int8.onnx"
```

Download the Marathi model:

```powershell
Invoke-WebRequest `
  -Uri "https://huggingface.co/parismitaglobalsolutions/indicconformer-sherpa-onnx/resolve/main/mr/model.int8.onnx" `
  -OutFile "models\indicconformer\mr\model.int8.onnx"
```

The shared `tokens.txt` file is included in this repository at:

`models/indicconformer/tokens.txt`

### 3. Verify downloaded model files

Run:

```powershell
Get-FileHash models\vosk-model-small-en-us-0.15.zip -Algorithm SHA256
Get-FileHash models\indicconformer\hi\model.int8.onnx -Algorithm SHA256
Get-FileHash models\indicconformer\mr\model.int8.onnx -Algorithm SHA256
```

Expected SHA256 checksums:

| File | SHA256 |
|---|---|
| Vosk English ZIP | `30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498` |
| Hindi ONNX | `915c71e04dd7e5378a4057fdebb252b3a587188e4e99db6d7ce0909ad5ad05fa` |
| Marathi ONNX | `1ea81e55c4b9b12624c9d02a5b9c1b6f7c871c78a55ff52d333f81cb5136eaf2` |

### 4. English Whisper model

NIKO uses the Faster-Whisper `base` model. It is downloaded automatically when required on first startup, unless it is already available in the local model cache.

## Run NIKO

Start the assistant:

```powershell
python main.py
```

Wait until the assistant reports that it is ready, then say:

**Hey Niko**

Example commands:

- Open Notepad.
- Open YouTube.
- Open GitHub.
- Find file notes.pdf.
- Explain Python loops.

Only supported and allow-listed actions are executed.

## Optional: Local AI responses with Ollama

Install Ollama from:

https://ollama.com/

Download the model:

```powershell
ollama pull llama3.2
```

Ollama is optional and is used for local AI responses.

## Development dependencies

For optional development/testing dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

## Important notes

- NIKO is designed for Windows.
- The wake phrase is detected offline using Vosk.
- Speech recognition models must be downloaded before running the assistant.
- The first Faster-Whisper model download may require an internet connection.
- Windows microphone privacy settings must allow desktop applications to access the microphone.
- Unknown commands are not executed as arbitrary shell commands.
- Model binaries, virtual environments and local environment files are excluded from Git using `.gitignore`.
