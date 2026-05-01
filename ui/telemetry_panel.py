from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QProgressBar,
)
from PySide6.QtCore import Qt, Signal


_GPS_FIX = {
    0: ("NO GPS",  "#f87171"),
    1: ("NO FIX",  "#f87171"),
    2: ("2D FIX",  "#fbbf24"),
    3: ("3D FIX",  "#4ade80"),
    4: ("DGPS",    "#4ade80"),
    5: ("RTK FLT", "#22d3ee"),
    6: ("RTK FIX", "#22d3ee"),
}

_TILE_BG     = "#212336"
_TILE_BORDER = "#2e3250"
_VALUE_COLOR = "#60efb7"
_TITLE_COLOR = "#5c6480"


class _ClickableFrame(QFrame):
    clicked        = Signal()
    double_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setCursor(Qt.PointingHandCursor)
        self._set_bg(_TILE_BG)

    def _set_bg(self, bg: str):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {_TILE_BORDER};
                border-radius: 6px;
            }}
        """)

    def enterEvent(self, event):
        self._set_bg("#2a2e47")
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._set_bg(_TILE_BG)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.double_clicked.emit()
        super().mouseDoubleClickEvent(event)


def _tile() -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setStyleSheet(f"""
        QFrame {{
            background-color: {_TILE_BG};
            border: 1px solid {_TILE_BORDER};
            border-radius: 6px;
        }}
    """)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(8, 6, 8, 6)
    layout.setSpacing(2)
    return frame, layout


def _title(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setStyleSheet(
        f"color: {_TITLE_COLOR}; font-size: 9px; font-weight: bold; "
        f"letter-spacing: 1px; background: transparent; border: none;"
    )
    return lbl


def _value(text: str = "—", color: str = _VALUE_COLOR, size: int = 15) -> QLabel:
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setStyleSheet(
        f"color: {color}; font-size: {size}px; font-weight: bold; "
        f"font-family: monospace; background: transparent; border: none;"
    )
    return lbl


def _bar(max_val: int = 100, color: str = _VALUE_COLOR) -> QProgressBar:
    bar = QProgressBar()
    bar.setRange(0, max_val)
    bar.setValue(0)
    bar.setTextVisible(False)
    bar.setFixedHeight(10)
    bar.setStyleSheet(f"""
        QProgressBar {{
            background: #2a2e47;
            border: none;
            border-radius: 3px;
        }}
        QProgressBar::chunk {{
            background: {color};
            border-radius: 3px;
        }}
    """)
    return bar


class TelemetryPanel(QWidget):
    arm_clicked  = Signal()
    mode_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(5)
        root.setContentsMargins(0, 2, 0, 2)

        # ── Row 1: Arm status + Mode ──────────────────────────
        row1 = QHBoxLayout()
        row1.setSpacing(5)

        arm_frame = _ClickableFrame()
        arm_layout = QVBoxLayout(arm_frame)
        arm_layout.setContentsMargins(8, 6, 8, 6)
        arm_layout.setSpacing(2)
        arm_layout.addWidget(_title("STATUS"))
        self.val_arm = _value("DISARMED", "#f87171")
        arm_layout.addWidget(self.val_arm)
        arm_frame.double_clicked.connect(self.arm_clicked)

        mode_frame = _ClickableFrame()
        mode_layout = QVBoxLayout(mode_frame)
        mode_layout.setContentsMargins(8, 6, 8, 6)
        mode_layout.setSpacing(2)
        mode_layout.addWidget(_title("MODE"))
        self.val_mode = _value("—", "#94a3b8")
        mode_layout.addWidget(self.val_mode)
        mode_frame.clicked.connect(self.mode_clicked)

        row1.addWidget(arm_frame)
        row1.addWidget(mode_frame)
        root.addLayout(row1)

        # ── Row 2: Battery ────────────────────────────────────
        bat_frame, bat_layout = _tile()
        bat_layout.addWidget(_title("BATTERY"))

        bat_row = QHBoxLayout()
        bat_row.setSpacing(8)
        self.bar_battery = _bar(100, "#4ade80")
        self.val_battery = _value("—%  —.—V", "#4ade80", size=12)
        bat_row.addWidget(self.bar_battery, 1)
        bat_row.addWidget(self.val_battery)
        bat_layout.addLayout(bat_row)
        root.addWidget(bat_frame)

        # ── Row 3: Speed + Heading ────────────────────────────
        row3 = QHBoxLayout()
        row3.setSpacing(5)

        spd_frame, spd_layout = _tile()
        spd_layout.addWidget(_title("SPEED"))
        self.val_speed = _value("— m/s")
        spd_layout.addWidget(self.val_speed)

        hdg_frame, hdg_layout = _tile()
        hdg_layout.addWidget(_title("HEADING"))
        self.val_heading = _value("—°")
        hdg_layout.addWidget(self.val_heading)

        row3.addWidget(spd_frame)
        row3.addWidget(hdg_frame)
        root.addLayout(row3)

        # ── Row 4: GPS ────────────────────────────────────────
        gps_frame, gps_layout = _tile()

        gps_header = QHBoxLayout()
        gps_header.setSpacing(0)
        gps_header.addWidget(_title("GPS"))
        gps_header.addStretch()
        self.val_gps_fix = _value("NO GPS", "#f87171", size=11)
        self.val_gps_sats = _value("0 SAT", "#5c6480", size=11)
        gps_header.addWidget(self.val_gps_fix)
        sep = QLabel("  ·  ")
        sep.setStyleSheet("color: #3a3f5c; background: transparent; border: none;")
        gps_header.addWidget(sep)
        gps_header.addWidget(self.val_gps_sats)
        gps_layout.addLayout(gps_header)

        self.val_gps_coords = _value("Waiting...", "#5c6480", size=10)
        gps_layout.addWidget(self.val_gps_coords)
        root.addWidget(gps_frame)

        # ── Row 5: RSSI ───────────────────────────────────────
        rssi_frame, rssi_layout = _tile()
        rssi_layout.addWidget(_title("RC LINK"))

        rssi_row = QHBoxLayout()
        rssi_row.setSpacing(8)
        self.bar_rssi = _bar(255, "#22d3ee")
        self.val_rssi = _value("— / —", "#22d3ee", size=11)
        rssi_row.addWidget(self.bar_rssi, 1)
        rssi_row.addWidget(self.val_rssi)
        rssi_layout.addLayout(rssi_row)
        root.addWidget(rssi_frame)

    # ── Public update methods ─────────────────────────────────

    def update_arm(self, armed: bool):
        if armed:
            self.val_arm.setText("ARMED")
            self._set_val_style(self.val_arm, "#4ade80", 15)
        else:
            self.val_arm.setText("DISARMED")
            self._set_val_style(self.val_arm, "#f87171", 15)

    def update_mode(self, mode: str):
        self.val_mode.setText(mode)
        self._set_val_style(self.val_mode, "#fcd34d", 15)

    def update_battery(self, voltage: float, percent: int):
        self.bar_battery.setValue(percent)
        color = "#4ade80" if percent >= 50 else "#fbbf24" if percent >= 20 else "#f87171"
        self.bar_battery.setStyleSheet(f"""
            QProgressBar {{ background: #2a2e47; border: none; border-radius: 3px; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 3px; }}
        """)
        self.val_battery.setText(f"{percent}%  {voltage:.1f}V")
        self._set_val_style(self.val_battery, color, 12)

    def update_speed(self, speed: float):
        self.val_speed.setText(f"{speed:.1f} m/s")

    def update_heading(self, heading: float):
        self.val_heading.setText(f"{int(heading)}°")

    def update_gps(self, fix_type: int, lat: float, lon: float, sats: int):
        label, color = _GPS_FIX.get(fix_type, ("UNKNOWN", "#f87171"))
        self.val_gps_fix.setText(label)
        self._set_val_style(self.val_gps_fix, color, 11)
        self.val_gps_sats.setText(f"{sats} SAT")
        if fix_type >= 3 and lat != 0.0:
            self.val_gps_coords.setText(f"{lat:.6f}°   {lon:.6f}°")
            self._set_val_style(self.val_gps_coords, "#94a3b8", 10)
        else:
            self.val_gps_coords.setText("Acquiring fix...")
            self._set_val_style(self.val_gps_coords, "#5c6480", 10)

    def update_rssi(self, rssi: int, remrssi: int):
        self.bar_rssi.setValue(rssi)
        pct = rssi / 255
        color = "#4ade80" if pct >= 0.6 else "#fbbf24" if pct >= 0.3 else "#f87171"
        self.bar_rssi.setStyleSheet(f"""
            QProgressBar {{ background: #2a2e47; border: none; border-radius: 3px; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 3px; }}
        """)
        pct_val = int(rssi / 254 * 100)
        self.val_rssi.setText(f"{pct_val}%")
        self._set_val_style(self.val_rssi, color, 11)

    def reset(self):
        self.val_arm.setText("DISARMED")
        self._set_val_style(self.val_arm, "#f87171", 15)
        self.val_mode.setText("—")
        self._set_val_style(self.val_mode, "#94a3b8", 15)
        self.bar_battery.setValue(0)
        self.val_battery.setText("—%  —.—V")
        self._set_val_style(self.val_battery, "#4ade80", 12)
        self.val_speed.setText("— m/s")
        self.val_heading.setText("—°")
        self.val_gps_fix.setText("NO GPS")
        self._set_val_style(self.val_gps_fix, "#f87171", 11)
        self.val_gps_sats.setText("0 SAT")
        self.val_gps_coords.setText("Waiting...")
        self.bar_rssi.setValue(0)
        self.val_rssi.setText("— / —")

    @staticmethod
    def _set_val_style(lbl: QLabel, color: str, size: int):
        lbl.setStyleSheet(
            f"color: {color}; font-size: {size}px; font-weight: bold; "
            f"font-family: monospace; background: transparent; border: none;"
        )
