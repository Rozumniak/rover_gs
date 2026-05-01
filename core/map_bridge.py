from PySide6.QtCore import QObject, Slot

class MapBridge(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent

    @Slot(float, float, str)
    def add_waypoint(self, lat, lon, wp_id):
        if self.main_window:
            self.main_window.waypoints.append({'id': wp_id, 'lat': lat, 'lon': lon})
            self.main_window.update_table_ui()

    @Slot(str)
    def remove_waypoint(self, wp_id):
        if self.main_window:
            self.main_window.waypoints = [wp for wp in self.main_window.waypoints if wp['id'] != wp_id]
            self.main_window.update_table_ui()

    @Slot()
    def clear_all_waypoints(self):
        if self.main_window:
            self.main_window.waypoints = []
            self.main_window.update_table_ui()

    @Slot(str, float, float)
    def update_waypoint_coords(self, wp_id, lat, lon):
        if self.main_window:
            for wp in self.main_window.waypoints:
                if wp['id'] == wp_id:
                    wp['lat'] = lat
                    wp['lon'] = lon
                    break
            self.main_window.update_table_ui()

    @Slot(float, float)
    def go_to_location(self, lat, lon):
        if self.main_window:
            self.main_window.command_go_to(lat, lon)

    @Slot()
    def cancel_target(self):
        if self.main_window:
            self.main_window.command_cancel_target()