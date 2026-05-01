import math
from pathlib import Path


def detect_map_bounds(maps_dir: Path) -> dict:
    """
    Scans the offline maps directory (z/x/y.png format) and calculates
    the GPS boundaries and the center point of the loaded area.
    """
    # Default bounds (Fallback centered around Vorzel area)
    bounds = {
        "lat_min": 50.40, "lat_max": 50.60,
        "lon_min": 30.00, "lon_max": 30.60,
        "center_lat": 50.5411, "center_lon": 30.1430,
        "min_zoom": 12
    }

    if not maps_dir.exists() or not maps_dir.is_dir():
        print(f"[MAP] Directory '{maps_dir}' not found. Using default bounds.")
        return bounds

    try:
        # Find all zoom level directories (folders with numeric names)
        zooms = [int(d.name) for d in maps_dir.iterdir() if d.is_dir() and d.name.isdigit()]
        if not zooms:
            return bounds

        # Use the minimum zoom level to determine the global bounding box
        z = min(zooms)
        z_dir = maps_dir / str(z)

        # Find all X coordinate directories within the chosen zoom level
        xs = [int(d.name) for d in z_dir.iterdir() if d.is_dir() and d.name.isdigit()]
        if not xs:
            return bounds

        # Determine the global X boundaries (longitude limits)
        global_min_x = min(xs)
        global_max_x = max(xs)

        # Gather all Y coordinates across all X directories to find latitude limits
        all_ys = []
        for x in xs:
            x_dir = z_dir / str(x)
            # Find all .png files and extract the Y coordinate from the filename
            ys = [int(f.stem) for f in x_dir.glob('*.png') if f.stem.isdigit()]
            all_ys.extend(ys)

        if not all_ys:
            return bounds

        global_min_y = min(all_ys)
        global_max_y = max(all_ys)

        def num2deg(xtile: int, ytile: int, zoom: int) -> tuple[float, float]:
            """Converts slippy map tile coordinates (x, y) to GPS coordinates (lat, lon)."""
            n = 2.0 ** zoom
            lon_deg = xtile / n * 360.0 - 180.0
            lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * ytile / n)))
            lat_deg = math.degrees(lat_rad)
            return lat_deg, lon_deg

        # Calculate the bounding box using the tile extremes
        # Note: ytile + 1 and xtile + 1 get the bottom-right corner of the tile
        lat_max, lon_min = num2deg(global_min_x, global_min_y, z)
        lat_min, lon_max = num2deg(global_max_x + 1, global_max_y + 1, z)

        bounds["lat_min"] = lat_min
        bounds["lat_max"] = lat_max
        bounds["lon_min"] = lon_min
        bounds["lon_max"] = lon_max

        # Calculate the starting center point using the first available column of tiles
        first_x = xs[0]
        first_x_dir = z_dir / str(first_x)
        first_x_ys = [int(f.stem) for f in first_x_dir.glob('*.png') if f.stem.isdigit()]

        # Find the center of this specific column of tiles
        center_lat_top, center_lon_left = num2deg(first_x, min(first_x_ys), z)
        center_lat_bot, center_lon_right = num2deg(first_x + 1, max(first_x_ys) + 1, z)

        bounds["center_lat"] = (center_lat_top + center_lat_bot) / 2.0
        bounds["center_lon"] = (center_lon_left + center_lon_right) / 2.0
        bounds["min_zoom"] = z

        print(f"[MAP] Dynamic bounds detected. Center: {bounds['center_lat']:.4f}, {bounds['center_lon']:.4f}")

    except Exception as e:
        print(f"[MAP] Error detecting bounds: {e}")

    return bounds