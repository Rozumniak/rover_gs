from PySide6.QtCore import QObject, QEvent, Qt, QTimer

class TableDropFilter(QObject):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Drop:
            table = self.main_window.ui.table_waypoints
            source_row = table.currentRow()
            target_row = table.rowAt(event.pos().y())
            if target_row == -1: target_row = len(self.main_window.waypoints) - 1

            event.setDropAction(Qt.IgnoreAction)
            event.accept()

            if source_row != target_row and source_row >= 0 and target_row >= 0:
                wp = self.main_window.waypoints.pop(source_row)
                self.main_window.waypoints.insert(target_row, wp)
                QTimer.singleShot(10, self.main_window.apply_drop_changes)
            return True
        return False