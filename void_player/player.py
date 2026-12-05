from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer


class AudioPlayer(QObject):
    position_changed = Signal(int)
    duration_changed = Signal(int)
    playback_state_changed = Signal(object)
    source_changed = Signal(str)
    error_occurred = Signal(str)
    track_ended = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.audio_output = QAudioOutput(self)
        self.media_player = QMediaPlayer(self)
        self.media_player.setAudioOutput(self.audio_output)

        self.media_player.positionChanged.connect(
            lambda position: self.position_changed.emit(int(position))
        )
        self.media_player.durationChanged.connect(
            lambda duration: self.duration_changed.emit(int(duration))
        )
        self.media_player.playbackStateChanged.connect(
            lambda state: self.playback_state_changed.emit(state)
        )
        self.media_player.errorOccurred.connect(self._handle_error)
        self.media_player.mediaStatusChanged.connect(self._handle_media_status)

    def open_file(self, file_path: str) -> None:
        path = Path(file_path).expanduser().resolve()
        if not path.is_file():
            self.error_occurred.emit("Não foi possível encontrar o arquivo selecionado.")
            return

        self.media_player.setSource(QUrl.fromLocalFile(str(path)))
        self.source_changed.emit(str(path))
        self.media_player.play()

    def play(self) -> None:
        self.media_player.play()

    def pause(self) -> None:
        self.media_player.pause()

    def toggle_playback(self) -> None:
        if self.media_player.isPlaying():
            self.pause()
        else:
            self.play()

    def set_position(self, position: int) -> None:
        self.media_player.setPosition(position)

    def set_volume(self, volume: int) -> None:
        self.audio_output.setVolume(max(0, min(volume, 100)) / 100)

    def _handle_media_status(self, status) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.track_ended.emit()

    def _handle_error(self, _error, error_string: str) -> None:
        if error_string:
            self.error_occurred.emit(error_string)
