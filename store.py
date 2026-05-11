"""
midi_engine.py
Real Launchpad MK2 MIDI I/O using python-rtmidi.
python-rtmidi ships pre-built wheels for Windows/Mac/Linux — no compilation needed.
"""

import threading
import time
import logging
from typing import Callable, Optional
from midi_map import NOTE_TO_PAD, PAD_TO_NOTE, CC_PADS, hex_to_velocity

log = logging.getLogger(__name__)

try:
    import rtmidi
    RTMIDI_AVAILABLE = True
except ImportError:
    RTMIDI_AVAILABLE = False
    log.warning("python-rtmidi not installed — MIDI disabled")


class MidiEngine:
    def __init__(self):
        self._midi_in  = None
        self._midi_out = None
        self._connected = False
        self._scan_thread: Optional[threading.Thread] = None
        self._running = False

        self.on_connect:    Optional[Callable[[str], None]] = None
        self.on_disconnect: Optional[Callable[[], None]]    = None
        self.on_press:      Optional[Callable[[str], None]] = None
        self.on_release:    Optional[Callable[[str], None]] = None

    # ── Connection ────────────────────────────────────────────────
    def start(self):
        self._running = True
        self._scan_thread = threading.Thread(target=self._scan_loop, daemon=True)
        self._scan_thread.start()

    def stop(self):
        self._running = False
        self._disconnect()

    def is_connected(self) -> bool:
        return self._connected

    def _find_launchpad(self):
        if not RTMIDI_AVAILABLE:
            return None, None
        try:
            tmp_in  = rtmidi.MidiIn()
            tmp_out = rtmidi.MidiOut()
            in_port  = next((i for i in range(tmp_in.get_port_count())
                             if "launchpad" in tmp_in.get_port_name(i).lower()), None)
            out_port = next((i for i in range(tmp_out.get_port_count())
                             if "launchpad" in tmp_out.get_port_name(i).lower()), None)
            del tmp_in, tmp_out
            return in_port, out_port
        except Exception as e:
            log.debug("MIDI scan error: %s", e)
            return None, None

    def _connect(self):
        in_port, out_port = self._find_launchpad()
        if in_port is None or out_port is None:
            return False
        try:
            self._midi_in  = rtmidi.MidiIn()
            self._midi_out = rtmidi.MidiOut()
            port_name = self._midi_in.get_port_name(in_port)
            self._midi_in.open_port(in_port)
            self._midi_out.open_port(out_port)
            self._midi_in.ignore_types(sysex=False, timing=True, active_sense=True)
            self._midi_in.set_callback(self._handle_message)
            self._connected = True
            self._reset_lights()
            log.info("Launchpad connected: %s", port_name)
            if self.on_connect:
                self.on_connect(port_name)
            return True
        except Exception as e:
            log.error("MIDI connect error: %s", e)
            self._cleanup_ports()
            return False

    def _disconnect(self):
        was_connected = self._connected
        self._cleanup_ports()
        if was_connected and self.on_disconnect:
            self.on_disconnect()

    def _cleanup_ports(self):
        self._connected = False
        try:
            if self._midi_in:
                self._midi_in.close_port()
                self._midi_in = None
        except Exception:
            pass
        try:
            if self._midi_out:
                self._midi_out.close_port()
                self._midi_out = None
        except Exception:
            pass

    def _scan_loop(self):
        while self._running:
            if not self._connected:
                self._connect()
            else:
                # Check device still present
                in_port, _ = self._find_launchpad()
                if in_port is None:
                    log.info("Launchpad disconnected")
                    self._disconnect()
            time.sleep(2)

    # ── MIDI message handler ──────────────────────────────────────
    def _handle_message(self, message, _data=None):
        msg, _delta = message
        if len(msg) < 3:
            return
        status, data1, data2 = msg[0], msg[1], msg[2]
        msg_type = status & 0xF0

        pad_id = None
        if msg_type == 0xB0:                   # CC (top row)
            pad_id = NOTE_TO_PAD.get(f"cc:{data1}")
        elif msg_type in (0x90, 0x80):         # Note On / Off
            pad_id = NOTE_TO_PAD.get(f"note:{data1}")

        if not pad_id:
            return

        pressed = (msg_type in (0x90, 0xB0)) and data2 > 0
        if pressed:
            if self.on_press:
                self.on_press(pad_id)
        else:
            if self.on_release:
                self.on_release(pad_id)

    # ── Lighting output ───────────────────────────────────────────
    def _send(self, msg: list):
        if self._midi_out:
            try:
                self._midi_out.send_message(msg)
            except Exception as e:
                log.debug("MIDI send error: %s", e)

    def _reset_lights(self):
        # SysEx reset to programmer mode
        self._send([0xF0, 0x00, 0x20, 0x29, 0x02, 0x18, 0x0E, 0x01, 0xF7])

    def set_pad_color(self, pad_id: str, hex_color: str):
        vel  = hex_to_velocity(hex_color)
        note = PAD_TO_NOTE.get(pad_id)
        if note is None:
            return
        if pad_id in CC_PADS:
            self._send([0xB0, note, vel])
        else:
            self._send([0x90, note, vel])

    def clear_all(self):
        for pad_id, note in PAD_TO_NOTE.items():
            if pad_id in CC_PADS:
                self._send([0xB0, note, 0])
            else:
                self._send([0x90, note, 0])

    def apply_profile(self, pads: dict):
        """Push a full profile's colours to the hardware."""
        self.clear_all()
        for pad_id, cfg in pads.items():
            if cfg.get("color"):
                self.set_pad_color(pad_id, cfg["color"])


# Singleton
engine = MidiEngine()
