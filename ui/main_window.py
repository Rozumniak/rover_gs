import json
from pymavlink import mavutil
import serial.tools.list_ports

from PySide6.QtWidgets import QMainWindow, QTableWidgetItem, QPushButton, QHeaderView, QMessageBox, \
    QApplication, QLabel, QVBoxLayout, QWidget, QSpacerItem, QSizePolicy
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtCore import Qt, QUrl, QSize, Signal
from PySide6.QtGui import QPixmap, QImage


class _VideoLabel(QLabel):
    """QLabel, соблюдающий 16:9. Double-click → fullscreen."""

    double_clicked = Signal()

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return width * 9 // 16

    def sizeHint(self) -> QSize:
        return QSize(352, 198)

    def minimumSizeHint(self) -> QSize:
        return QSize(160, 90)

    def mouseDoubleClickEvent(self, event):
        self.double_clicked.emit()
        super().mouseDoubleClickEvent(event)


class _FullscreenOverlay(QWidget):
    """Безрамочный fullscreen-виджет для отображения видео."""

    def __init__(self):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background-color: black;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.display_label = QLabel("No Signal")
        self.display_label.setAlignment(Qt.AlignCenter)
        self.display_label.setStyleSheet(
            "color: white; font-size: 24px; background: black;"
        )
        layout.addWidget(self.display_label)

        self.btn_close = QPushButton("✕", self)
        self.btn_close.setFixedSize(48, 48)
        self.btn_close.setStyleSheet("""
            QPushButton {
                background: rgba(0, 0, 0, 0.55);
                color: white;
                border: none;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover { background: #c0392b; }
        """)
        self.btn_close.clicked.connect(self.hide)

        self._minimap_view = None

    def init_minimap(self, html: str, base_url):
        if self._minimap_view is None:
            self._minimap_view = QWebEngineView(self)
            self._minimap_view.setFixedSize(280, 190)
            self._minimap_view.move(10, 10)
            self._minimap_view.raise_()
        self._minimap_view.setHtml(html, base_url)

    def update_rover(self, lat: float, lon: float, heading: float):
        if self._minimap_view:
            self._minimap_view.page().runJavaScript(
                f"updateRoverPosition({lat}, {lon}, {heading});"
            )

    def hide_rover(self):
        if self._minimap_view:
            self._minimap_view.page().runJavaScript("hideRoverMarker();")

    def sync_mission(self, waypoints: list):
        if self._minimap_view:
            import json
            wps_json = json.dumps([{'lat': wp['lat'], 'lon': wp['lon']} for wp in waypoints])
            self._minimap_view.page().runJavaScript(f"loadMission({wps_json});")

    def open(self, text: str, pixmap=None):
        if pixmap and not pixmap.isNull():
            screen_size = self.screen().size() if self.screen() else QSize(1920, 1080)
            self.display_label.setPixmap(
                pixmap.scaled(screen_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            self.display_label.setText("")
        else:
            self.display_label.setPixmap(QPixmap())
            self.display_label.setText(text)
        self.showFullScreen()

    def update_frame(self, pixmap: QPixmap):
        if not self.isVisible() or pixmap.isNull():
            return
        screen_size = self.screen().size() if self.screen() else QSize(1920, 1080)
        self.display_label.setPixmap(
            pixmap.scaled(screen_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        )
        self.display_label.setText("")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.btn_close.move(self.width() - 48, 0)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.hide()
        super().keyPressEvent(event)

    def mouseDoubleClickEvent(self, event):
        self.hide()
        super().mouseDoubleClickEvent(event)

class _CenteredMessageBox(QMessageBox):
    def showEvent(self, event):
        super().showEvent(event)
        screen = self.screen() or QApplication.primaryScreen()
        geo = screen.availableGeometry()
        self.move(geo.center().x() - self.width() // 2, geo.center().y() - self.height() // 2)


import config

from ui.ui_mainwindow import Ui_MainWindow
from ui.table_filter import TableDropFilter
from ui.telemetry_panel import TelemetryPanel
from core.map_bridge import MapBridge
from PySide6.QtWidgets import QHBoxLayout

from core.mavlink_uploader import MissionUploaderThread
from core.mavlink_downloader import MissionDownloaderThread
from core.connection_thread import ConnectionThread
from core.telemetry_thread import TelemetryThread
from core.video_thread import VideoThread
from utils.geo import detect_map_bounds


class GroundControlStation(QMainWindow):
    def __init__(self):
        super().__init__()

        self.waypoints = []
        self._is_updating_table = False
        self.master = None
        self.telemetry_thread = None
        self.connection_thread = None
        self._last_heading = 0.0
        self._map_centered_on_rover = False
        self._armed = False
        self._current_mode_id = 0
        self._video_thread = None

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.refresh_ports()

        self.btn_download = QPushButton("📥 Download Mission")
        self.btn_download.setStyleSheet(
            "background-color: #1565c0; color: white; font-weight: bold; padding: 8px; border-radius: 6px;")
        self.btn_download.setEnabled(False)

        self.btn_upload = QPushButton("🚀 Upload to Autopilot")
        self.btn_upload.setStyleSheet(
            "background-color: #1a7a44; color: white; font-weight: bold; padding: 8px; border-radius: 6px;")
        self.btn_upload.setEnabled(False)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        btn_row.addWidget(self.btn_download)
        btn_row.addWidget(self.btn_upload)
        self.ui.verticalLayout_wp.addLayout(btn_row)

        self.setup_video()
        self.setup_map()
        self.setup_table()
        self.setup_telemetry()
        self.setup_signals()

    # ── Popups ────────────────────────────────────────────────

    def _msg(self, icon, title: str, text: str):
        box = _CenteredMessageBox(self)
        box.setIcon(icon)
        box.setWindowTitle(title)
        box.setText(text)
        layout = box.layout()
        layout.addItem(
            QSpacerItem(500, 0, QSizePolicy.Minimum, QSizePolicy.Expanding),
            layout.rowCount(), 0, 1, layout.columnCount(),
        )
        box.exec()

    # ── Ports ─────────────────────────────────────────────────

    def refresh_ports(self):
        self.ui.combo_connection_type.clear()
        self.ui.combo_connection_type.addItem(f"{config.DEFAULT_CONNECTION} (Default)")
        ports = serial.tools.list_ports.comports()
        for port in sorted(ports):
            if port.description == "n/a" or port.hwid == "n/a":
                continue
            self.ui.combo_connection_type.addItem(f"{port.device} ({port.description})")

    # ── Setup ─────────────────────────────────────────────────

    def setup_video(self):
        old = self.ui.label_video_stream
        layout = self.ui.verticalLayout_video
        layout.removeWidget(old)
        old.deleteLater()

        self.video_label = _VideoLabel("No Signal")
        self.video_label.setAlignment(Qt.AlignCenter)

        self.video_label.setScaledContents(True)

        self.video_label.setStyleSheet("background-color: black; color: white; font-size: 14px;")
        layout.addWidget(self.video_label)
        self.ui.label_video_stream = self.video_label

        self._fullscreen_overlay = _FullscreenOverlay()
        self.video_label.double_clicked.connect(self._open_video_fullscreen)

        if config.RTSP_URL:
            self._video_thread = VideoThread(config.RTSP_URL, config.VIDEO_WIDTH, config.VIDEO_HEIGHT)
            self._video_thread.frame_ready.connect(self._on_video_frame)
            self._video_thread.stream_lost.connect(self._on_stream_lost)
            self._video_thread.stream_active.connect(self._on_stream_active)
            self._video_thread.start()

    def _open_video_fullscreen(self):
        pix = self.video_label.pixmap()
        self._fullscreen_overlay.open(
            self.video_label.text(),
            pix if pix and not pix.isNull() else None,
        )

    def _on_video_frame(self, image: QImage):
        pixmap = QPixmap.fromImage(image)
        # self.video_label.setPixmap(
        #     pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        # )
        # self.video_label.setText("")
        # self._fullscreen_overlay.update_frame(pixmap)

        # if self._fullscreen_overlay.isVisible():
        #     self._fullscreen_overlay.update_frame(pixmap)
        # else:
        #     self.video_label.setPixmap(
        #         pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        #     )
        if self._fullscreen_overlay.isVisible():
            self._fullscreen_overlay.update_frame(pixmap)
        else:
            self.video_label.setPixmap(pixmap)
            self.video_label.setText("")
    def _on_stream_lost(self):
        self.video_label.setPixmap(QPixmap())
        self.video_label.setText("No Signal")
        self._fullscreen_overlay.display_label.setPixmap(QPixmap())
        self._fullscreen_overlay.display_label.setText("No Signal")

    def _on_stream_active(self):
        self.video_label.setText("")

    def setup_telemetry(self):
        self.telemetry_panel = TelemetryPanel()
        self.ui.verticalLayout_telemetry.addWidget(self.telemetry_panel)

    def setup_table(self):
        self.ui.table_waypoints.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.ui.table_waypoints.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.ui.table_waypoints.setColumnWidth(2, 35)
        self.ui.table_waypoints.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.drop_filter = TableDropFilter(self)
        self.ui.table_waypoints.viewport().installEventFilter(self.drop_filter)

    def setup_map(self):
        self.web_view = QWebEngineView()
        self.web_view.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
        self.web_view.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)

        self.bridge = MapBridge(self)
        self.channel = QWebChannel()
        self.channel.registerObject("backend", self.bridge)
        self.web_view.page().setWebChannel(self.channel)

        with open(config.HTML_PATH, "r", encoding="utf-8") as f:
            html_map = f.read()

        bounds = detect_map_bounds(config.MAPS_DIR)

        css_abs_path = (config.LEAFLET_DIR / "leaflet.css").as_uri()
        js_abs_path = (config.LEAFLET_DIR / "leaflet.js").as_uri()

        html_map = html_map.replace("LEAFLET_CSS_PATH", css_abs_path)
        html_map = html_map.replace("LEAFLET_JS_PATH", js_abs_path)
        html_map = html_map.replace("VAR_LAT_MIN", str(bounds["lat_min"]))
        html_map = html_map.replace("VAR_LAT_MAX", str(bounds["lat_max"]))
        html_map = html_map.replace("VAR_LON_MIN", str(bounds["lon_min"]))
        html_map = html_map.replace("VAR_LON_MAX", str(bounds["lon_max"]))
        html_map = html_map.replace("VAR_CENTER_LAT", str(bounds["center_lat"]))
        html_map = html_map.replace("VAR_CENTER_LON", str(bounds["center_lon"]))
        html_map = html_map.replace("VAR_MIN_ZOOM", str(bounds["min_zoom"]))

        baseUrl = QUrl.fromLocalFile(str(config.WEB_DIR) + "/")
        self.web_view.setHtml(html_map, baseUrl)

        with open(config.WEB_DIR / "minimap.html", "r", encoding="utf-8") as f:
            mini_html = f.read()
        mini_html = mini_html.replace("LEAFLET_CSS_PATH", css_abs_path)
        mini_html = mini_html.replace("LEAFLET_JS_PATH", js_abs_path)
        mini_html = mini_html.replace("VAR_CENTER_LAT", str(bounds["center_lat"]))
        mini_html = mini_html.replace("VAR_CENTER_LON", str(bounds["center_lon"]))
        mini_html = mini_html.replace("VAR_MIN_ZOOM", str(bounds["min_zoom"]))
        self._fullscreen_overlay.init_minimap(mini_html, baseUrl)

        if hasattr(self.ui, 'label_map_placeholder'):
            self.ui.label_map_placeholder.deleteLater()

        self.ui.verticalLayout_map.addWidget(self.web_view)

    def setup_signals(self):
        self.ui.btn_connect.clicked.connect(self.on_connect_clicked)
        self.ui.table_waypoints.itemChanged.connect(self.on_table_item_changed)
        self.btn_upload.clicked.connect(self.on_upload_clicked)
        self.btn_download.clicked.connect(self.on_download_clicked)
        self.ui.btn_refresh_ports.clicked.connect(self.refresh_ports)
        self.telemetry_panel.arm_clicked.connect(self._on_arm_toggle)
        self.telemetry_panel.mode_clicked.connect(self._on_mode_cycle)

    # ── Connection ────────────────────────────────────────────

    def on_connect_clicked(self):
        if self.master is not None:
            self._disconnect()
            return

        raw_connection = self.ui.combo_connection_type.currentText().split(" ")[0]
        baud = 57600 if "ACM" in raw_connection else config.DEFAULT_BAUD

        self.ui.btn_connect.setEnabled(False)
        self.ui.btn_connect.setText("Connecting...")
        self.ui.combo_connection_type.setEnabled(False)

        self.connection_thread = ConnectionThread(raw_connection, baud)
        self.connection_thread.connected.connect(self._on_connected)
        self.connection_thread.failed.connect(self._on_connect_failed)
        self.connection_thread.start()

    def _on_connected(self, master):
        self.master = master
        self.ui.btn_connect.setEnabled(True)
        self.ui.btn_connect.setText("Disconnect")
        self.ui.btn_connect.setStyleSheet(
            "background-color: #7f1d1d; color: white; font-weight: bold; border-radius: 6px;")
        self.btn_upload.setEnabled(True)
        self.btn_download.setEnabled(True)

        self.telemetry_thread = TelemetryThread(master)
        self.telemetry_thread.heartbeat_received.connect(self._on_heartbeat)
        self.telemetry_thread.battery_updated.connect(self._on_battery)
        self.telemetry_thread.speed_updated.connect(self._on_speed)
        self.telemetry_thread.heading_updated.connect(self._on_heading)
        self.telemetry_thread.gps_updated.connect(self._on_gps)
        self.telemetry_thread.rssi_updated.connect(self._on_rssi)
        self.telemetry_thread.start()

    def _on_connect_failed(self, message: str):
        self.ui.btn_connect.setEnabled(True)
        self.ui.btn_connect.setText("Connect")
        self.ui.btn_connect.setStyleSheet("")
        self.ui.combo_connection_type.setEnabled(True)
        self._msg(QMessageBox.Critical, "Connection Error", f"Failed to connect:\n{message}")

    def _disconnect(self):
        if self.telemetry_thread:
            self.telemetry_thread.stop()
            self.telemetry_thread = None
        self.master = None
        self.ui.btn_connect.setText("Connect")
        self.ui.btn_connect.setStyleSheet("")
        self.ui.combo_connection_type.setEnabled(True)
        self.btn_upload.setEnabled(False)
        self.btn_download.setEnabled(False)
        self.telemetry_panel.reset()
        self._last_heading = 0.0
        self._map_centered_on_rover = False
        self.web_view.page().runJavaScript("hideRoverMarker();")
        self._fullscreen_overlay.hide_rover()

    # ── Telemetry slots ───────────────────────────────────────

    _CYCLE_MODES = [0, 4, 10]  # MANUAL, HOLD, AUTO
    _MODE_NAME_TO_ID = {"MANUAL": 0, "HOLD": 4, "AUTO": 10}

    def _on_heartbeat(self, mode: str, armed: bool):
        self._armed = armed
        self._current_mode_id = self._MODE_NAME_TO_ID.get(mode, self._current_mode_id)
        self.telemetry_panel.update_arm(armed)
        self.telemetry_panel.update_mode(mode)

    def _on_arm_toggle(self):
        if not self.master:
            return
        try:
            self.master.mav.command_long_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
                0,
                0 if self._armed else 1,
                0, 0, 0, 0, 0, 0,
            )
        except Exception as e:
            self._msg(QMessageBox.Critical, "MAVLink Error", str(e))

    def _on_mode_cycle(self):
        if not self.master:
            return
        try:
            cur = self._current_mode_id
            modes = self._CYCLE_MODES
            idx = modes.index(cur) if cur in modes else -1
            next_mode = modes[(idx + 1) % len(modes)]
            self.master.mav.command_long_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_CMD_DO_SET_MODE,
                0,
                mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
                next_mode,
                0, 0, 0, 0, 0,
            )
        except Exception as e:
            self._msg(QMessageBox.Critical, "MAVLink Error", str(e))

    def _on_battery(self, voltage: float, percent: int):
        self.telemetry_panel.update_battery(voltage, percent)

    def _on_speed(self, speed: float):
        self.telemetry_panel.update_speed(speed)

    def _on_heading(self, heading: float):
        self._last_heading = heading
        self.telemetry_panel.update_heading(heading)

    def _on_gps(self, fix_type: int, lat: float, lon: float, sats: int):
        self.telemetry_panel.update_gps(fix_type, lat, lon, sats)
        if fix_type >= 3 and lat != 0.0:
            self.web_view.page().runJavaScript(
                f"updateRoverPosition({lat}, {lon}, {self._last_heading});"
            )
            self._fullscreen_overlay.update_rover(lat, lon, self._last_heading)
            if not self._map_centered_on_rover:
                self.web_view.page().runJavaScript(
                    f"map.setView([{lat}, {lon}], 17);"
                )
                self._map_centered_on_rover = True
        else:
            self.web_view.page().runJavaScript("hideRoverMarker();")
            self._fullscreen_overlay.hide_rover()

    def _on_rssi(self, rssi: int, remrssi: int):
        self.telemetry_panel.update_rssi(rssi, remrssi)

    # ── Waypoints ────────────────────────────────────────────

    def apply_drop_changes(self):
        self.update_table_ui()
        self.sync_js_route()

    def update_table_ui(self):
        self._is_updating_table = True
        self.ui.table_waypoints.setRowCount(0)

        for i, wp in enumerate(self.waypoints):
            self.ui.table_waypoints.insertRow(i)
            item_lat = QTableWidgetItem(f"{wp['lat']:.6f}")
            item_lat.setData(Qt.UserRole, wp['id'])
            item_lon = QTableWidgetItem(f"{wp['lon']:.6f}")

            btn_del = QPushButton("❌")
            btn_del.setCursor(Qt.PointingHandCursor)
            btn_del.setStyleSheet("color: #ff4d4d; border: none; font-size: 14px; background: transparent;")
            btn_del.clicked.connect(self.create_delete_callback(wp['id']))

            self.ui.table_waypoints.setItem(i, 0, item_lat)
            self.ui.table_waypoints.setItem(i, 1, item_lon)
            self.ui.table_waypoints.setCellWidget(i, 2, btn_del)

        labels = [str(i + 1) for i in range(len(self.waypoints))]
        self.ui.table_waypoints.setVerticalHeaderLabels(labels)
        self._is_updating_table = False
        self._fullscreen_overlay.sync_mission(self.waypoints)

    def create_delete_callback(self, wp_id):
        return lambda: self.delete_waypoint_by_id(wp_id)

    def delete_waypoint_by_id(self, wp_id):
        self.waypoints = [wp for wp in self.waypoints if wp['id'] != wp_id]
        self.update_table_ui()
        self.web_view.page().runJavaScript(f"removeWaypointFromPython('{wp_id}');")

    def sync_js_route(self):
        ordered_ids = [wp['id'] for wp in self.waypoints]
        self.web_view.page().runJavaScript(f"reorderWaypointsFromPython({json.dumps(ordered_ids)});")

    def on_table_item_changed(self, item):
        if self._is_updating_table:
            return
        row = item.row()
        col = item.column()
        wp_id = self.ui.table_waypoints.item(row, 0).data(Qt.UserRole)
        try:
            new_val = float(item.text().replace(',', '.'))
        except ValueError:
            return
        for wp in self.waypoints:
            if wp['id'] == wp_id:
                if col == 0:
                    wp['lat'] = new_val
                if col == 1:
                    wp['lon'] = new_val
                self.web_view.page().runJavaScript(
                    f"updateWaypointFromPython('{wp_id}', {wp['lat']}, {wp['lon']});"
                )
                self._fullscreen_overlay.sync_mission(self.waypoints)
                break

    # ── MAVLink commands ─────────────────────────────────────

    def command_go_to(self, lat, lon):
        if not self.master:
            self._msg(QMessageBox.Warning, "Connection Error",
                      "Rover is not connected.\nPlease establish a connection.")
            return
        try:
            self.master.mav.mission_item_int_send(
                self.master.target_system, self.master.target_component, 0,
                mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT, mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
                2, 1, 0, 0, 0, 0, int(lat * 1e7), int(lon * 1e7), 0
            )
            self.web_view.page().runJavaScript(f"setTargetMarker({lat}, {lon});")
        except Exception as e:
            self._msg(QMessageBox.Critical, "MAVLink Error", str(e))

    def command_cancel_target(self):
        if not self.master:
            return
        try:
            self.master.mav.command_long_send(
                self.master.target_system, self.master.target_component,
                mavutil.mavlink.MAV_CMD_DO_SET_MODE, 0,
                mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, 4, 0, 0, 0, 0, 0
            )
            self.web_view.page().runJavaScript("removeTargetMarker();")
        except Exception as e:
            self._msg(QMessageBox.Critical, "MAVLink Error", str(e))

    # ── Mission upload ────────────────────────────────────────

    def on_upload_clicked(self):
        if not self.waypoints:
            self._msg(QMessageBox.Warning, "Warning", "Route is empty.")
            return
        self.btn_upload.setEnabled(False)
        self.btn_download.setEnabled(False)
        self.btn_upload.setText("⏳ Uploading...")
        if self.telemetry_thread:
            self.telemetry_thread.pause()
        self.upload_thread = MissionUploaderThread(self.master, self.waypoints)
        self.upload_thread.progress.connect(lambda msg: print(f"[UPLOAD]: {msg}"))
        self.upload_thread.finished.connect(self.on_upload_finished)
        self.upload_thread.start()

    def on_upload_finished(self, success, message):
        if self.telemetry_thread:
            self.telemetry_thread.resume()
        self.btn_upload.setEnabled(True)
        self.btn_upload.setText("🚀 Upload to Autopilot")
        self.btn_download.setEnabled(True)
        if success:
            self._msg(QMessageBox.Information, "Success", message)
        else:
            self._msg(QMessageBox.Critical, "Upload Error", message)

    def on_download_clicked(self):
        self.btn_download.setEnabled(False)
        self.btn_download.setText("⏳ Downloading...")
        self.btn_upload.setEnabled(False)
        if self.telemetry_thread:
            self.telemetry_thread.pause()

        self.download_thread = MissionDownloaderThread(self.master)
        self.download_thread.progress.connect(lambda msg: print(f"[DOWNLOAD]: {msg}"))
        self.download_thread.finished.connect(self.on_download_finished)
        self.download_thread.start()

    def on_download_finished(self, success: bool, waypoints: list, message: str):
        if self.telemetry_thread:
            self.telemetry_thread.resume()
        self.btn_download.setEnabled(True)
        self.btn_download.setText("📥 Download Mission")
        self.btn_upload.setEnabled(True)

        if not success:
            self._msg(QMessageBox.Critical, "Download Error", message)
            return

        if not waypoints:
            self._msg(QMessageBox.Information, "Download", message)
            return

        self.waypoints = waypoints
        self.update_table_ui()

        js_wps = json.dumps([{'id': wp['id'], 'lat': wp['lat'], 'lon': wp['lon']} for wp in waypoints])
        self.web_view.page().runJavaScript(f"loadMissionFromPython({js_wps});")
        self._msg(QMessageBox.Information, "Download", message)

    # ── Lifecycle ────────────────────────────────────────────

    def closeEvent(self, event):
        if self.telemetry_thread:
            self.telemetry_thread.stop()
        if self._video_thread:
            self._video_thread.stop()
        super().closeEvent(event)
