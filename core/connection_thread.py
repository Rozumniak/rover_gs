from PySide6.QtCore import QThread, Signal
from pymavlink import mavutil


class ConnectionThread(QThread):
    connected = Signal(object)
    failed = Signal(str)

    def __init__(self, connection_string: str, baud: int):
        super().__init__()
        self._connection_string = connection_string
        self._baud = baud

    def run(self):
        try:
            master = mavutil.mavlink_connection(self._connection_string, baud=self._baud)
            master.wait_heartbeat(timeout=10)
            self.connected.emit(master)
        except Exception as e:
            self.failed.emit(str(e))
