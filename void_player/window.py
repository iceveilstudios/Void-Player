from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import (
    QFileDialog,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .artwork import load_track_artwork
from .history import clear_session, load_recent_tracks, load_session, save_recent_tracks, save_session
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
        self.setMinimumSize(820, 600)
        self.resize(1040, 720)

        self.audio = AudioPlayer(self)
        self.playlist: list[str] = []
        self.current_index = -1
        self.seeking = False
        self.shuffle_enabled = False
        self.repeat_enabled = False
        self._updating_playlist = False
        self.accent_color = QColor("#d52b3f")

        self._build_ui()
        self._connect_signals()
        self._apply_style()
        self._update_artwork_glow()
        self.audio.set_volume(70)

    def _build_ui(self):
        central = QWidget(self)
        root = QVBoxLayout(central)
        root.setContentsMargins(25, 20, 25, 18)
        root.setSpacing(13)

        header = QHBoxLayout()
        brand = QLabel("VOID PLAYER")
        brand.setObjectName("brand")
        available_fonts = set(QFontDatabase.families())
        brand_font = next(
            (name for name in ("Aptos Display", "Segoe UI", "Trebuchet MS", "DejaVu Sans")
             if name in available_fonts),
            "Sans Serif",
        )
        title_font = QFont(brand_font, 19, QFont.Weight.Bold)
        title_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3)
        brand.setFont(title_font)

        version = QLabel("0.5.0")
        version.setObjectName("muted")
        header.addWidget(brand)
        header.addStretch()
        header.addWidget(version)
        root.addLayout(header)

        separator = QWidget()
        separator.setFixedHeight(1)
        separator.setObjectName("separator")
        root.addWidget(separator)

        content = QHBoxLayout()
        content.setSpacing(22)

        sidebar = QVBoxLayout()
        sidebar.setSpacing(9)
        playlist_header = QHBoxLayout()
        playlist_title = QLabel("LISTA DE REPRODUÇÃO")
        playlist_title.setObjectName("sectionTitle")
        self.track_count = QLabel("0 MÚSICAS")
        self.track_count.setObjectName("muted")
        playlist_header.addWidget(playlist_title)
        playlist_header.addStretch()
        playlist_header.addWidget(self.track_count)
        sidebar.addLayout(playlist_header)

        self.playlist_widget = QListWidget()
        self.playlist_widget.setObjectName("playlist")
        self.playlist_widget.setMinimumWidth(250)
        self.playlist_widget.setIconSize(QSize(48, 48))
        self.playlist_widget.setSpacing(5)
        self.playlist_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar.addWidget(self.playlist_widget, 1)

        self.add_button = QPushButton("＋  ADICIONAR MÚSICAS")
        self.add_button.setObjectName("openButton")
        self.add_button.setMinimumHeight(40)
        sidebar.addWidget(self.add_button)
        content.addLayout(sidebar, 1)

        player_panel = QVBoxLayout()
        player_panel.setSpacing(11)
        player_panel.addStretch(1)

        self.cover = QLabel("SEM CAPA")
        self.cover.setObjectName("cover")
        self.cover.setFixedSize(190, 190)
        self.cover.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover.setScaledContents(False)
        player_panel.addWidget(self.cover, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.track_title = QLabel("NENHUMA MÚSICA SELECIONADA")
        self.track_title.setObjectName("trackTitle")
        self.track_title.setMaximumHeight(58)
        self.track_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.track_title.setWordWrap(True)
        self.track_subtitle = QLabel("ADICIONE MÚSICAS À SUA LISTA")
        self.track_subtitle.setObjectName("muted")
        self.track_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        player_panel.addWidget(self.track_title)
        player_panel.addWidget(self.track_subtitle)

        self.progress = QSlider(Qt.Orientation.Horizontal)
        self.progress.setRange(0, 0)
        self.progress.setEnabled(False)
        player_panel.addWidget(self.progress)

        time_row = QHBoxLayout()
        self.current_time = QLabel("00:00")
        self.total_time = QLabel("00:00")
        self.current_time.setObjectName("muted")
        self.total_time.setObjectName("muted")
        time_row.addWidget(self.current_time)
        time_row.addStretch()
        time_row.addWidget(self.total_time)
        player_panel.addLayout(time_row)

        controls = QHBoxLayout()
        controls.setSpacing(9)
        controls.addStretch()
        self.previous_button = QPushButton("|◀")
        self.previous_button.setToolTip("Música anterior")
        self.play_button = QPushButton("▶")
        self.play_button.setObjectName("playButton")
        self.play_button.setToolTip("Reproduzir / Pausar")
        self.next_button = QPushButton("▶|")
        self.next_button.setToolTip("Próxima música")
        for button in (self.previous_button, self.play_button, self.next_button):
            button.setMinimumSize(49, 44)
            controls.addWidget(button)
        controls.addStretch()
        player_panel.addLayout(controls)

        modes = QHBoxLayout()
        modes.setSpacing(8)
        self.shuffle_button = QPushButton("ALEATÓRIO: DESLIGADO")
        self.shuffle_button.setCheckable(True)
        self.shuffle_button.setToolTip("Reproduzir em ordem aleatória")
        self.repeat_button = QPushButton("REPETIR: DESLIGADO")
        self.repeat_button.setCheckable(True)
        self.repeat_button.setToolTip("Repetir a música atual")
        modes.addWidget(self.shuffle_button)
        modes.addWidget(self.repeat_button)
        player_panel.addLayout(modes)

        volume_row = QHBoxLayout()
        volume_label = QLabel("VOLUME")
        volume_label.setObjectName("muted")
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        volume_row.addWidget(volume_label)
        volume_row.addStretch()
        volume_row.addWidget(self.volume_slider)
        player_panel.addLayout(volume_row)
        player_panel.addStretch(1)

        content.addLayout(player_panel, 2)
        root.addLayout(content, 1)

        footer = QLabel("ICEVEIL STUDIOS")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(footer)
        self.setCentralWidget(central)

    def _connect_signals(self):
        self.add_button.clicked.connect(self._choose_files)
        self.play_button.clicked.connect(self._toggle_playback)
        self.previous_button.clicked.connect(self._previous_track)
        self.next_button.clicked.connect(self._next_track)
        self.shuffle_button.clicked.connect(self._toggle_shuffle)
        self.repeat_button.clicked.connect(self._toggle_repeat)
        self.playlist_widget.itemClicked.connect(self._play_selected_track)
        self.playlist_widget.currentRowChanged.connect(self._selection_changed)
        self.progress.sliderPressed.connect(self._begin_seek)
        self.progress.sliderReleased.connect(self._finish_seek)
        self.volume_slider.valueChanged.connect(self.audio.set_volume)

        self.audio.position_changed.connect(self._update_position)
        self.audio.duration_changed.connect(self._update_duration)
        self.audio.playback_state_changed.connect(self._update_play_button)
        self.audio.source_changed.connect(self._update_track_name)
        self.audio.error_occurred.connect(self._show_player_error)
        self.audio.track_ended.connect(self._handle_track_ended)

    def _sync_audio_queue(self):
        self.audio.set_queue(self.playlist, self.current_index)
        self.audio.set_shuffle(self.shuffle_enabled)
        self.audio.set_repeat(self.repeat_enabled)

    def offer_recent_tracks(self):
        session = load_session()
        if session:
            tracks = session["tracks"]
            dialog = QMessageBox(self)
            dialog.setWindowTitle("VOID PLAYER")
            dialog.setText(
                f"Encontramos uma sessão anterior com {len(tracks)} música(s).\n"
                "Deseja restaurar sua fila?"
            )
            dialog.setIcon(QMessageBox.Icon.Question)
            restore_button = dialog.addButton(
                "RESTAURAR SESSÃO", QMessageBox.ButtonRole.AcceptRole
            )
            new_button = dialog.addButton(
                "NOVA SESSÃO", QMessageBox.ButtonRole.ActionRole
            )
            dialog.addButton("CANCELAR", QMessageBox.ButtonRole.RejectRole)
            dialog.exec()

            if dialog.clickedButton() is restore_button:
                self.playlist = tracks
                self.current_index = session["current_index"]
                self.shuffle_enabled = session["shuffle"]
                self.repeat_enabled = session["repeat"]
                self._sync_audio_queue()
                self._refresh_playlist()
                self._update_mode_buttons()
                self._load_current_track()
            elif dialog.clickedButton() is new_button:
                clear_session()
                self.playlist = []
                self.current_index = -1
                self._sync_audio_queue()
                self._refresh_playlist()
            return

        recent_tracks = load_recent_tracks()
        if recent_tracks:
            dialog = QMessageBox(self)
            dialog.setWindowTitle("VOID PLAYER")
            dialog.setText(
                f"Encontramos {len(recent_tracks)} música(s) no histórico recente.\n"
                "Deseja adicioná-las à fila?"
            )
            dialog.setIcon(QMessageBox.Icon.Question)
            recent_button = dialog.addButton(
                "ABRIR RECENTES", QMessageBox.ButtonRole.AcceptRole
            )
            dialog.addButton("COMEÇAR VAZIO", QMessageBox.ButtonRole.RejectRole)
            dialog.exec()
            if dialog.clickedButton() is recent_button:
                self.playlist = recent_tracks
                self.current_index = 0
                self._sync_audio_queue()
                self._refresh_playlist()
                self._load_current_track()

    def _choose_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Adicionar arquivos de áudio", str(Path.home()), AUDIO_FILTER
        )
        if not files:
            return

        added = []
        for file_path in files:
            path = str(Path(file_path).expanduser().resolve())
            if path not in self.playlist and Path(path).is_file():
                self.playlist.append(path)
                added.append(path)

        if not added:
            return

        save_recent_tracks(added)
        self._sync_audio_queue()
        if self.current_index < 0:
            self.current_index = 0
            self._refresh_playlist()
            self._load_current_track()
        else:
            self._refresh_playlist()
            self._save_current_session()

    def _refresh_playlist(self):
        self._updating_playlist = True
        self.playlist_widget.clear()
        for index, path in enumerate(self.playlist):
            item = QListWidgetItem(Path(path).stem)
            item.setToolTip(path)
            item.setSizeHint(QSize(230, 62))
            artwork, _ = load_track_artwork(path)
            if artwork is not None:
                item.setIcon(QIcon(artwork.scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)))
            self.playlist_widget.addItem(item)
            if index == self.current_index:
                item.setText("▶  " + Path(path).stem)
        if 0 <= self.current_index < len(self.playlist):
            self.playlist_widget.setCurrentRow(self.current_index)
        self._updating_playlist = False
        self.track_count.setText(
            f"{len(self.playlist)} MÚSICA" if len(self.playlist) == 1
            else f"{len(self.playlist)} MÚSICAS"
        )

    def _selection_changed(self, row):
        if self._updating_playlist or row < 0 or row >= len(self.playlist):
            return
        self.current_index = row
        self.audio.set_queue_index(row)
        self._save_current_session()

    def _play_selected_track(self, item):
        row = self.playlist_widget.row(item)
        if 0 <= row < len(self.playlist):
            self.current_index = row
            self._refresh_playlist()
            self._load_current_track()

    def _load_current_track(self):
        if 0 <= self.current_index < len(self.playlist):
            self.audio.set_queue_index(self.current_index)
            self._refresh_playlist()
            self.audio.open_file(self.playlist[self.current_index])
            self._save_current_session()

    def _toggle_playback(self):
        if self.current_index < 0:
            self._choose_files()
        else:
            self.audio.toggle_playback()

    def _previous_track(self):
        if not self.playlist:
            return
        if self.audio.position() > 3000:
            self.audio.set_position(0)
            return
        self.current_index = self.audio.previous_track()
        if self.current_index >= 0:
            self._load_current_track()

    def _next_track(self):
        if not self.playlist:
            return
        self._advance_track()

    def _advance_track(self, track_ended=False):
        if not self.playlist:
            return

        next_index = self.audio.next_track(track_ended=track_ended)
        if next_index < 0:
            return

        self.current_index = next_index
        self._load_current_track()

    def _handle_track_ended(self):
        self._advance_track(track_ended=True)

    def _toggle_shuffle(self, checked):
        self.shuffle_enabled = checked
        self.audio.set_shuffle(checked)
        self._update_mode_buttons()
        self._save_current_session()

    def _toggle_repeat(self, checked):
        self.repeat_enabled = checked
        self.audio.set_repeat(checked)
        self._update_mode_buttons()
        self._save_current_session()

    def _update_mode_buttons(self):
        self.shuffle_button.setText("ALEATÓRIO: LIGADO" if self.shuffle_enabled else "ALEATÓRIO: DESLIGADO")
        self.repeat_button.setText("REPETIR: LIGADO" if self.repeat_enabled else "REPETIR: DESLIGADO")
        self.shuffle_button.setChecked(self.shuffle_enabled)
        self.repeat_button.setChecked(self.repeat_enabled)

    def _save_current_session(self):
        if self.playlist and self.current_index >= 0:
            save_session(
                self.playlist,
                self.current_index,
                self.shuffle_enabled,
                self.repeat_enabled,
            )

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

    def _update_track_name(self, file_path):
        path = Path(file_path)
        self.track_title.setText(path.stem)
        self.track_title.setToolTip(path.stem)
        self.track_subtitle.setText("ARQUIVO DE ÁUDIO LOCAL")
        pixmap, color = load_track_artwork(str(path))
        if pixmap is not None:
            self.cover.setPixmap(
                pixmap.scaled(
                    self.cover.size(),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
            self.cover.setText("")
        else:
            self.cover.clear()
            self.cover.setText("NO ARTWORK")
        self._set_accent(color or QColor("#d52b3f"))

    def _set_accent(self, color: QColor):
        self.accent_color = QColor(color)
        self._apply_style()
        self._update_artwork_glow()

    def _update_artwork_glow(self):
        glow = QGraphicsDropShadowEffect(self.cover)
        glow.setBlurRadius(34)
        glow.setOffset(0, 0)
        glow_color = QColor(self.accent_color)
        glow_color.setAlpha(125)
        glow.setColor(glow_color)
        self.cover.setGraphicsEffect(glow)

    def _update_play_button(self, state):
        from PySide6.QtMultimedia import QMediaPlayer
        self.play_button.setText(
            "Ⅱ" if state == QMediaPlayer.PlaybackState.PlayingState else "▶"
        )

    def _show_player_error(self, message):
        if message:
            QMessageBox.warning(self, "Void Player", message)

    def closeEvent(self, event):
        self._save_current_session()
        self.audio.shutdown()
        super().closeEvent(event)

    def _apply_style(self):
        accent = self.accent_color.name()
        accent_hover = self.accent_color.lighter(118).name()
        red, green, blue, _ = self.accent_color.getRgb()
        ambient_glow = f"rgba({red}, {green}, {blue}, 58)"
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background-color: #050505;
                color: #eeeeee;
                font-family: "Segoe UI", "DejaVu Sans", sans-serif;
                font-size: 9pt;
            }}
            QLabel#brand {{
                color: #f4f4f4;
                font-size: 19pt;
                font-weight: 800;
                padding: 7px 13px;
                border-radius: 9px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ambient_glow}, stop:1 rgba(5, 5, 5, 0));
            }}
            QLabel#sectionTitle {{
                color: #eeeeee;
                font-size: 9pt;
                font-weight: 800;
                letter-spacing: 1px;
            }}
            QLabel#trackTitle {{
                color: #f2f2f2;
                font-size: 13pt;
                font-weight: 700;
            }}
            QLabel#muted, QLabel#footer {{
                color: #858585;
                font-size: 8pt;
                letter-spacing: 1px;
            }}
            QLabel#cover {{
                background-color: #101010;
                color: #666666;
                border: 1px solid #292929;
                border-radius: 7px;
                font-size: 8pt;
                letter-spacing: 2px;
                font-weight: 700;
            }}
            QWidget#separator {{ background-color: #292929; }}
            QListWidget#playlist {{
                background: #0b0b0b;
                border: 1px solid #262626;
                border-radius: 6px;
                padding: 5px;
                outline: 0;
            }}
            QListWidget#playlist::item {{
                color: #bdbdbd;
                padding: 11px 8px;
                border-radius: 4px;
                margin: 2px 0;
            }}
            QListWidget#playlist::item:selected {{
                background: #211014;
                color: #ffffff;
                border-left: 2px solid {accent};
            }}
            QPushButton {{
                background-color: #171717;
                color: #e5e5e5;
                border: 1px solid #333333;
                border-radius: 5px;
                padding: 8px 10px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: #242424;
                border-color: {accent};
            }}
            QPushButton:checked {{
                background-color: #251116;
                border-color: {accent};
                color: #ffffff;
            }}
            QPushButton#openButton {{
                background-color: #111111;
                border: 1px solid {accent};
                color: #ffffff;
                letter-spacing: 1px;
            }}
            QPushButton#openButton:hover {{
                background-color: #1d1d1d;
                border-color: {accent_hover};
            }}
            QPushButton#playButton {{
                background-color: {accent};
                color: #ffffff;
                border: 1px solid {accent};
                font-size: 15pt;
            }}
            QPushButton#playButton:hover {{
                background-color: {accent_hover};
            }}
            QSlider::groove:horizontal {{
                background: #292929;
                height: 5px;
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: #eeeeee;
                width: 12px;
                margin: -4px 0;
                border-radius: 2px;
            }}
            QSlider::sub-page:horizontal {{ background: {accent}; }}
        """)
