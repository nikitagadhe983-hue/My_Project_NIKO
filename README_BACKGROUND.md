# VoiceSmart Assistant — Background mode

This version does not open a Tkinter dashboard. It listens for the phrase **Hey VoiceSmart**, then executes supported commands.

## Install
Open PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install Ollama separately if you want local AI answers: https://ollama.com/ then run `ollama pull llama3.2`.

## Run

```powershell
python main.py
```

Say e.g.:
- "Hey VoiceSmart open Notepad"
- "Hey VoiceSmart open YouTube"
- "Hey VoiceSmart find file notes.pdf"
- "Hey VoiceSmart what time is it"
- "Hey VoiceSmart explain Python loops"

## Run without a visible terminal (after testing)
Create `run_voice_smart.vbs` in this folder with:

```vbscript
Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\\PATH\\TO\\VoiceSmartAssistant"
WshShell.Run """C:\\PATH\\TO\\VoiceSmartAssistant\\.venv\\Scripts\\pythonw.exe"" ""C:\\PATH\\TO\\VoiceSmartAssistant\\main.py""", 0, False
```
Replace both example paths with your real folder path. Double-click the VBS file to start hidden. Use Task Manager to end `pythonw.exe` if you need to stop it; testing with `python main.py` first is recommended.

## Notes
- Wake-phrase detection currently uses Google's online speech recognition, so the microphone is continuously sampled and audio recognition requires internet. It is not an offline wake-word engine.
- Supported actions are deliberately allow-listed. Unknown commands are sent to Ollama as questions, not executed as arbitrary shell commands.
- File search is limited to Desktop, Documents and Downloads. Destructive actions are not implemented.
- Windows microphone privacy permission must allow desktop apps to use the microphone.
