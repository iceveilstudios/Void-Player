from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
)

from .player import AudioPlayer


AUDIO_FILTER = (
    "Audio files (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.opus *.wma);;"
    "All files (*)"
)


def format_time(milliseconds: int) -> str:
    total_seconds = max(0, milliseconds // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}" if hours else f"{minutes:02}:{seconds:02}"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("VOID PLAYER")
        self.setMinimumSize(430, 390)
        self.resize(500, 440)

        self.audio = AudioPlayer(self)
        self.playlist: list[str] = []
        self.current_index = -1
        self.seeking = False

        self._build_ui()
        self._connect_signals()
        self._apply_style()
        self.audio.set_volume(70)

    def _build_ui(self):
        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()
        brand = QLabel("VOID PLAYER")
        brand.setObjectName("brand")
        version = QLabel("MVP 0.1.0")
        version.setObjectName("muted")
        header.addWidget(brand)
        header.addStretch()
        header.addWidget(version)
        layout.addLayout(header)

        separator = QWidget()
        separator.setFixedHeight(1)
        separator.setObjectName("separator")
        layout.addWidget(separator)

        self.track_title = QLabel("NO MUSIC SELECTED")
        self.track_title.setObjectName("trackTitle")
        self.track_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.track_title.setWordWrap(True)

        self.track_subtitle = QLabel("OPEN A LOCAL AUDIO FILE")
        self.track_subtitle.setObjectName("muted")
        self.track_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addStretch(1)
        layout.addWidget(self.track_title)
        layout.addWidget(self.track_subtitle)
        layout.addStretch(1)

        self.open_button = QPushButton("＋   OPEN MUSIC")
        self.open_button.setObjectName("openButton")
        self.open_button.setMinimumHeight(42)
        layout.addWidget(self.open_button)

        self.progress = QSlider(Qt.Orientation.Horizontal)
        self.progress.setRange(0, 0)
        self.progress.setEnabled(False)
        layout.addWidget(self.progress)

        time_row = QHBoxLayout()
        self.current_time = QLabel("00:00")
        self.total_time = QLabel("00:00")
        self.current_time.setObjectName("muted")
        self.total_time.setObjectName("muted")
        time_row.addWidget(self.current_time)
        time_row.addStretch()
        time_row.addWidget(self.total_time)
        layout.addLayout(time_row)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        controls.addStretch()

        self.previous_button = QPushButton("|◀")
        self.previous_button.setToolTip("Previous track")
        self.play_button = QPushButton("▶")
        self.play_button.setObjectName("playButton")
        self.play_button.setToolTip("Play / Pause")
        self.next_button = QPushButton("▶|")
        self.next_button.setToolTip("Next track")

        for button in (self.previous_button, self.play_button, self.next_button):
            button.setMinimumSize(48, 42)
            controls.addWidget(button)

        controls.addStretch()
        layout.addLayout(controls)

        volume_row = QHBoxLayout()
        volume_label = QLabel("VOLUME")
        volume_label.setObjectName("muted")
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.setMaximumWidth(150)
        volume_row.addWidget(volume_label)
        volume_row.addStretch()
        volume_row.addWidget(self.volume_slider)
        layout.addLayout(volume_row)

        footer = QLabel("ICEVEIL STUDIOS")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)
        layout.addWidget(footer)

        self.setCentralWidget(central)

    def _connect_signals(self):
        self.open_button.clicked.connect(self._choose_files)
        self.play_button.clicked.connect(self._toggle_playback)
        self.previous_button.clicked.connect(self._previous_track)
        self.next_button.clicked.connect(self._next_track)
        self.progress.sliderPressed.connect(self._begin_seek)
        self.progress.sliderReleased.connect(self._finish_seek)
        self.volume_slider.valueChanged.connect(self.audio.set_volume)

        self.audio.position_changed.connect(self._update_position)
        self.audio.duration_changed.connect(self._update_duration)
        self.audio.playback_state_changed.connect(self._update_play_button)
        self.audio.source_changed.connect(self._update_track_name)
        self.audio.error_occurred.connect(self._show_player_error)

    def _choose_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Open audio files", str(Path.home()), AUDIO_FILTER
        )
        if not files:
            return
        self.playlist = files
        self.current_index = 0
        self._load_current_track()

    def _load_current_track(self):
        if 0 <= self.current_index < len(self.playlist):
            self.audio.open_file(self.playlist[self.current_index])

    def _toggle_playback(self):
        if self.current_index < 0:
            self._choose_files()
        else:
            self.audio.toggle_playback()

    def _previous_track(self):
        if self.playlist:
            self.current_index = max(0, self.current_index - 1)
            self._load_current_track()

    def _next_track(self):
        if self.playlist:
            self.current_index = min(len(self.playlist) - 1, self.current_index + 1)
            self._load_current_track()

    def _begin_seek(self):
        self.seeking = True

    def _finish_seek(self):
        self.seeking = False
        self.audio.set_position(self.progress.value())

    def _update_position(self, position):
        if not self.seeking:
            self.progress.setValue(position)
        self.current_time.setText(format_time(position))

    def _update_duration(self, duration):
        self.progress.setRange(0, max(0, duration))
        self.progress.setEnabled(duration > 0)
        self.total_time.setText(format_time(duration))

    def _update_track_name(self, name):
        self.track_title.setText(name)
        self.track_subtitle.setText("LOCAL AUDIO FILE")

    def _update_play_button(self, state):
        from PySide6.QtMultimedia import QMediaPlayer
        self.play_button.setText(
            "Ⅱ" if state == QMediaPlayer.PlaybackState.PlayingState else "▶"
        )

    def _show_player_error(self, message):
        if message:
            QMessageBox.warning(self, "Void Player", message)

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #101010;
                color: #e6e6e6;
                font-family: "DejaVu Sans", sans-serif;
                font-size: 10pt;
            }
            QLabel#brand {
                color: #f0f0f0;
                font-size: 17pt;
                font-weight: 800;
                letter-spacing: 2px;
            }
            QLabel#trackTitle {
                color: #f2f2f2;
                font-size: 14pt;
                font-weight: 700;
            }
            QLabel#muted, QLabel#footer {
                color: #858585;
                font-size: 8pt;
                letter-spacing: 1px;
            }
            QWidget#separator { background-color: #393939; }
            QPushButton {
                background-color: #252525;
                color: #dddddd;
                border: 1px solid #484848;
                border-radius: 4px;
                padding: 7px 12px;
                font-weight: 700;
            }
            QPushButton:hover {
                background-color: #343434;
                border-color: #777777;
            }
            QPushButton#openButton {
                background-color: #303030;
                border: 1px solid #777777;
                color: #ffffff;
                letter-spacing: 1px;
            }
            QPushButton#playButton {
                background-color: #dddddd;
                color: #111111;
                border: 1px solid #f0f0f0;
                font-size: 15pt;
            }
            QSlider::groove:horizontal {
                background: #383838;
                height: 5px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #e0e0e0;
                width: 12px;
                margin: -4px 0;
                border-radius: 2px;
            }
            QSlider::sub-page:horizontal { background: #aaaaaa; }
        """)
