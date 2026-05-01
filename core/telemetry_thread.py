import threading

from PySide6.QtCore import QThread, Signal
from pymavlink import mavutil


_ROVER_MODES = {
    0: "MANUAL", 1: "ACRO", 3: "STEERING", 4: "HOLD",
    5: "LOITER", 6: "FOLLOW", 10: "AUTO", 11: "RTL", 15: "GUIDED",
}


class TelemetryThread(QThread):
    heartbeat_received = Signal(str, bool)        # mode, armed
    battery_updated    = Signal(float, int)       # voltage V, percent %
    speed_updated      = Signal(float)            # groundspeed m/s
    heading_updated    = Signal(float)            # degrees 0-359
    gps_updated        = Signal(int, float, float, int)  # fix_type, lat, lon, satellites
    rssi_updated       = Signal(int, int)         # rssi, remrssi (0-255)

    def __init__(self, connection):
        super().__init__()
        self.master = connection
        self._running = True
        self._active = threading.Event()
        self._active.set()  # running by default

    def pause(self):
        self._active.clear()

    def resume(self):
        self._active.set()

    def stop(self):
        self._running = False
        self._active.set()  # unblock if paused so the loop can exit
        self.wait()

    def run(self):
        while self._running:
            if not self._active.wait(timeout=0.1):
                continue  # paused — check _running and loop
            try:
                msg = self.master.recv_match(blocking=True, timeout=0.5)
                if msg is not None:
                    self._dispatch(msg)
            except Exception:
                pass

    def _dispatch(self, msg):
        t = msg.get_type()

        if t == 'HEARTBEAT' and msg.type != mavutil.mavlink.MAV_TYPE_GCS:
            mode = _ROVER_MODES.get(msg.custom_mode, f"MODE {msg.custom_mode}")
            armed = bool(msg.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
            self.heartbeat_received.emit(mode, armed)

        elif t == 'SYS_STATUS':
            voltage = msg.voltage_battery / 1000.0
            percent = max(0, msg.battery_remaining)
            self.battery_updated.emit(voltage, percent)

        elif t == 'VFR_HUD':
            self.speed_updated.emit(msg.groundspeed)
            self.heading_updated.emit(float(msg.heading))

        elif t == 'GPS_RAW_INT':
            self.gps_updated.emit(
                msg.fix_type,
                msg.lat / 1e7,
                msg.lon / 1e7,
                msg.satellites_visible,
            )

        elif t == 'RC_CHANNELS':
            # rssi: 0-254, 255 = unknown
            if msg.rssi != 255:
                self.rssi_updated.emit(msg.rssi, 254)
