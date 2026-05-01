from PySide6.QtCore import QThread, Signal
from pymavlink import mavutil


class MissionDownloaderThread(QThread):
    progress = Signal(str)
    finished = Signal(bool, list, str)  # success, waypoints, message

    def __init__(self, connection):
        super().__init__()
        self.master = connection

    def run(self):
        try:
            self.progress.emit("Requesting mission count...")
            self.master.mav.mission_request_list_send(
                self.master.target_system,
                self.master.target_component
            )

            msg = self.master.recv_match(type='MISSION_COUNT', blocking=True, timeout=5)
            if not msg:
                self.finished.emit(False, [], "Timeout: rover did not respond")
                return

            count = msg.count
            if count == 0:
                self.finished.emit(True, [], "Mission on rover is empty")
                return

            self.progress.emit(f"Downloading {count} items...")
            waypoints = []

            for i in range(count):
                self.master.mav.mission_request_int_send(
                    self.master.target_system,
                    self.master.target_component,
                    i
                )
                item = self.master.recv_match(
                    type=['MISSION_ITEM_INT', 'MISSION_ITEM'],
                    blocking=True, timeout=3
                )
                if not item:
                    self.finished.emit(False, [], f"Timeout waiting for item {i}")
                    return

                self.progress.emit(f"Item {i + 1}/{count}")

                if item.seq == 0:
                    continue  # skip HOME point

                if item.get_type() == 'MISSION_ITEM_INT':
                    lat = item.x / 1e7
                    lon = item.y / 1e7
                else:
                    lat = float(item.x)
                    lon = float(item.y)

                waypoints.append({
                    'id': f'dl_{item.seq}',
                    'lat': lat,
                    'lon': lon,
                })

            self.master.mav.mission_ack_send(
                self.master.target_system,
                self.master.target_component,
                mavutil.mavlink.MAV_MISSION_ACCEPTED
            )

            self.finished.emit(True, waypoints, f"Downloaded {len(waypoints)} waypoints")

        except Exception as e:
            self.finished.emit(False, [], str(e))
