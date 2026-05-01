# config.py
import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

WEB_DIR = BASE_DIR / "web"
LEAFLET_DIR = WEB_DIR / "leaflet"
HTML_PATH = WEB_DIR / "index.html"

_custom_maps = os.getenv("CUSTOM_MAPS_DIR")
if _custom_maps and _custom_maps.strip():
    MAPS_DIR = Path(_custom_maps)
else:
    MAPS_DIR = WEB_DIR / "maps"


RTSP_URL     = os.getenv("RTSP_URL", "")
VIDEO_WIDTH  = int(os.getenv("VIDEO_WIDTH",  "1920"))
VIDEO_HEIGHT = int(os.getenv("VIDEO_HEIGHT", "1080"))

DEFAULT_CONNECTION = os.getenv("DEFAULT_CONNECTION", "udp:127.0.0.1:14550")
DEFAULT_BAUD = int(os.getenv("DEFAULT_BAUD", "57600"))

DISABLE_GPU = os.getenv("DISABLE_GPU_ACCELERATION", "False").lower() in ("true", "1", "yes")

if DISABLE_GPU:
    os.environ["QT_WEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"