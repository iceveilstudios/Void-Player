# VOID PLAYER

A lightweight, offline-first desktop music player by Iceveil Studios.

**Stage:** MVP foundation  
**Platforms:** Linux and Windows  
**Language:** Python  
**Interface:** PySide6  
**Audio:** Qt Multimedia

## MVP goals

- Open local audio files
- Play and pause
- Move between files selected in the same file-picker session
- Seek through the current track
- Control volume
- Display filename and playback duration

## Requirements

- Python 3.10+
- PySide6

## Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

**Linux**
```bash
source .venv/bin/activate
```

**Windows**
```powershell
.venv\Scripts\Activate.ps1
```

Install and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Audio formats

Qt Multimedia uses the multimedia backend available on the operating system. MP3, WAV, FLAC, OGG, M4A and other formats depend on the backend and installed codecs.

## Project structure

```text
void-player/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── void_player/
    ├── __init__.py
    ├── app.py
    ├── player.py
    └── window.py
```

This is the first MVP foundation. Library management, permanent playlists, skins, visualizers, lyrics, session restoration, global shortcuts and system-tray integration are planned for later milestones.

## License

To be defined by the project maintainers.
