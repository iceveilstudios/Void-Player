# VOID PLAYER

A lightweight, offline-first desktop music player by Iceveil Studios/thighito.

**Version:** 0.3.0  
**Platforms:** Linux and Windows  
**Language:** Python  
**Interface:** PySide6  
**Audio:** Qt Multimedia

## Current features

- Open local audio files
- Play and pause
- Move between files selected in the same file-picker session
- Save up to 50 recently opened tracks locally
- Offer to reopen recent music or choose new files at startup
- Automatically skip tracks that have been moved or deleted
- Seek through the current track
- Control volume
- Display filename and playback duration
- Read embedded album artwork when available
- Extract a dominant artwork color for the interface accent
- Keep the interface background black while adapting the artwork glow, play button and progress bar to the current track

Recent-track history is stored on the computer in the application's data directory. Music files are not copied or uploaded. The history stores file paths, so a track may no longer be available if it is moved or deleted.

When a file has no embedded artwork or its artwork cannot be read, VOID PLAYER uses a restrained red accent.

## Requirements

- Python 3.10+
- PySide6
- Mutagen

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

Embedded cover extraction is handled by Mutagen and depends on the audio file containing artwork metadata. External folder artwork lookup is not included yet.

## Project structure

```text
void-player/
├── main.py
├── requirements.txt
├── README.md
└── void_player/
    ├── __init__.py
    ├── app.py
    ├── artwork.py
    ├── history.py
    ├── player.py
    └── window.py
```

## Planned

Permanent playlists, shuffle and repeat modes, richer metadata display, visualizers, lyrics, global shortcuts, system-tray integration and packaging are planned for later milestones.

## License

To be defined by the project maintainers.
