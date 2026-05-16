import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

Gst.init(None)


class VideoThread(QThread):
    frame_ready   = Signal(QImage)
    stream_lost   = Signal()
    stream_active = Signal()

    _RETRY_MS = 3000

    def __init__(self, url: str, width: int = 1920, height: int = 1080):
        super().__init__()
        self._url    = url
        self._width  = width
        self._height = height
        self._running = True

    def stop(self):
        self._running = False
        self.wait()

    def run(self):
        while self._running:
            self._run_pipeline()
            if self._running:
                self.stream_lost.emit()
                self.msleep(self._RETRY_MS)

    # ── Pipeline ──────────────────────────────────────────────

    def _run_pipeline(self):
        # desc = (
        #     f'rtspsrc location="{self._url}" latency=0 buffer-mode=0 tcp-timeout=0 '
        #     '! rtph265depay '
        #     '! h265parse '
        #     '! avdec_h265 '
        #     '! videoconvert '
        #     f'! video/x-raw,format=RGB,width={self._width},height={self._height} '
        #     '! appsink name=sink sync=false max-buffers=1 drop=true'
        # )
        desc = (
            f'rtspsrc location="{self._url}" latency=0 buffer-mode=0 drop-on-latency=true '
            'protocols=udp tcp-timeout=5000000 '
            '! decodebin '
            '! videoconvert '
            '! video/x-raw,format=RGB '
            '! appsink name=sink sync=false max-buffers=1 drop=true'
        )
        try:
            pipeline = Gst.parse_launch(desc)
        except Exception:
            return

        sink = pipeline.get_by_name('sink')
        bus  = pipeline.get_bus()

        pipeline.set_state(Gst.State.PLAYING)

        first = True
        while self._running:
            sample = sink.emit('try-pull-sample', 50 * Gst.MSECOND)
            if sample is not None:
                if first:
                    self.stream_active.emit()
                    first = False
                self._emit_frame(sample)

            msg = bus.pop_filtered(Gst.MessageType.ERROR | Gst.MessageType.EOS)
            if msg is not None:
                break

        pipeline.set_state(Gst.State.NULL)

    def _emit_frame(self, sample):
        buf  = sample.get_buffer()
        caps = sample.get_caps()
        st   = caps.get_structure(0)
        w    = st.get_int('width').value
        h    = st.get_int('height').value

        ok, mi = buf.map(Gst.MapFlags.READ)
        if ok:
            # .copy() is required: the buffer becomes invalid after unmap
            image = QImage(bytes(mi.data), w, h, w * 3, QImage.Format.Format_RGB888).copy()
            buf.unmap(mi)
            self.frame_ready.emit(image)
