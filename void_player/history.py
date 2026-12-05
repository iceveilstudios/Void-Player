import json
from pathlib import Path

from PySide6.QtCore import QStandardPaths


MAX_RECENT_TRACKS = 50
HISTORY_FILENAME = "recent_tracks.json"


def _history_file() -> Path:
    data_location = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppDataLocation
    )
    data_dir = (
        Path(data_location)
        if data_location
        else Path.home() / ".void-player"
    )

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / HISTORY_FILENAME


def load_recent_tracks() -> list[str]:
    history_file = _history_file()

    try:
        data = json.loads(history_file.read_text(encoding="utf-8"))
        stored_tracks = data.get("tracks", [])
    except (OSError, json.JSONDecodeError, AttributeError, TypeError):
        return []

    if not isinstance(stored_tracks, list):
        return []

    available_tracks = []
    for item in stored_tracks:
        if not isinstance(item, str):
            continue
        path = Path(item).expanduser()
        if path.is_file():
            resolved = str(path.resolve())
            if resolved not in available_tracks:
                available_tracks.append(resolved)

    if available_tracks != stored_tracks:
        _write_history(available_tracks)

    return available_tracks[-MAX_RECENT_TRACKS:]


def save_recent_tracks(new_tracks: list[str]) -> list[str]:
    recent_tracks = load_recent_tracks()

    for item in new_tracks:
        path = Path(item).expanduser()
        if not path.is_file():
            continue

        resolved = str(path.resolve())
        if resolved in recent_tracks:
            recent_tracks.remove(resolved)
        recent_tracks.append(resolved)

    recent_tracks = recent_tracks[-MAX_RECENT_TRACKS:]
    _write_history(recent_tracks)
    return recent_tracks


def _write_history(tracks: list[str]) -> None:
    history_file = _history_file()
    temporary_file = history_file.with_suffix(".tmp")
    payload = {"tracks": tracks}

    try:
        temporary_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary_file.replace(history_file)
    except OSError:
        try:
            temporary_file.unlink(missing_ok=True)
        except OSError:
            pass
