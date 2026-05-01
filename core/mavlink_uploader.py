from PySide6.QtCore import QThread, Signal
from pymavlink import mavutil

class MissionUploaderThread(QThread):
    progress = Signal(str)
    finished = Signal(bool, str)

    def __init__(self, connection, waypoints):
        super().__init__()
        self.master = connection
        self.waypoints = waypoints

    def run(self):
        try:
            if not self.master:
                self.finished.emit(False, "Not connected to rover!")
                return

            self.progress.emit("Clearing old mission...")
            self.master.mav.mission_clear_all_send(self.master.target_system, self.master.target_component)
            ack = self.master.recv_match(type='MISSION_ACK', blocking=True, timeout=3)
            if not ack or ack.type != 0:
                self.finished.emit(False, "Rover did not respond to mission clear")
                return

            count = len(self.waypoints) + 1
            self.progress.emit(f"Sending point count: {count} (including HOME)")
            self.master.mav.mission_count_send(self.master.target_system, self.master.target_component, count)

            for i in range(count):
                req = self.master.recv_match(type=['MISSION_REQUEST_INT', 'MISSION_REQUEST'], blocking=True, timeout=3)
                if not req:
                    self.finished.emit(False, f"Timeout: Rover did not request point {i}")
                    return

                seq = req.seq

                if seq == 0:
                    wp = self.waypoints[0]
                    self.progress.emit("Sending HOME point (seq=0)...")
                else:
                    wp = self.waypoints[seq - 1]
                    self.progress.emit(f"Sending waypoint #{seq}...")

                self.master.mav.mission_item_int_send(
                    self.master.target_system,
                    self.master.target_component,
                    seq,
                    mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
                    mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
                    0, 1, 0, 0, 0, 0,
                    int(wp['lat'] * 1e7),
                    int(wp['lon'] * 1e7),
                    0
                )

            ack = self.master.recv_match(type='MISSION_ACK', blocking=True, timeout=3)
            if ack and ack.type == 0:
                self.finished.emit(True, "Mission uploaded successfully!")
            else:
                self.finished.emit(False, f"Ack error: {ack.type if ack else 'Timeout'}")

        except Exception as e:
            self.finished.emit(False, f"System error: {str(e)}")