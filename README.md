# VOID PLAYER

A lightweight, offline-first desktop music player by Iceveil Studios/thighito.

**Versão:** 0.5.0  
**Platforms:** Linux and Windows  
**Engine:** C (miniaudio)  
**Interface and complementary features:** Python + PySide6  
**Audio:** VOID Engine (native C) + Qt Multimedia fallback

## Recursos atuais

- Open and queue multiple local audio files
- Add more tracks without replacing the current queue
- Lista lateral com capas e reprodução com um clique
- Play, pause, previous and next track controls
- Shuffle playback
- Repeat the current track
- Automatically advance when a track ends
- Restore the previous queue and current track on next launch
- Persist queue, selected track and playback modes locally
- Keep a recent-track list for compatibility with earlier versions
- Automatically skip tracks that have been moved or deleted
- Seek through the current track and control volume
- Display filename and playback duration
- Read embedded album artwork when available
- Extrair a cor predominante da capa para os destaques da interface
- Keep the interface background black while adapting the artwork glow, play button and progress bar to the current track

Os dados da sessão e do histórico recente são armazenados localmente in the application's data directory. Music files are not copied or uploaded. The session stores file paths, so a track may no longer be available if it is moved or deleted.

Quando uma música não possui capa incorporada ou ela não pode ser lida, o VOID PLAYER utiliza o vermelho como cor de destaque.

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

The native VOID Engine uses miniaudio for MP3, WAV, FLAC and OGG/Vorbis playback. M4A, AAC, Opus, WMA and formats not decoded by the native engine continue through the Qt Multimedia fallback. The available formats in that fallback depend on the operating-system backend and installed codecs.

Embedded cover extraction is handled by Mutagen and depends on the audio file containing artwork metadata. External folder artwork lookup is not included yet.

## Project structure

```text
void-player/
├── Backup/
├── Distribuicao/
├── .github/
├── packaging/
├── void_player/
│   ├── __init__.py
│   ├── app.py
│   ├── artwork.py
│   ├── history.py
│   ├── player.py
│   └── window.py
├── main.py
├── requirements.txt
├── CMakeLists.txt\n└── README.md
```

## Planned

Richer metadata display, visualizers, lyrics, global shortcuts and system-tray integration.

## License

To be defined by the project maintainers.
