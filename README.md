"""
app.py — Launchpad MK2 Controller
Main entry point. Runs a pywebview window serving the HTML UI,
with a Python API bridge exposed to JavaScript.
"""

import json
import os
import sys
import threading
import time
import logging
import copy

import webview

import store
import actions
from midi_engine import engine as midi_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
log = logging.getLogger(__name__)

# ── State ─────────────────────────────────────────────────────────
app_data          = store.load()
current_profile_id = app_data["profiles"][0]["id"]
toggle_states: dict = {}
hold_timers:   dict = {}
_window = None   # set after webview.create_window


def get_profile(pid: str) -> dict:
    for p in app_data["profiles"]:
        if p["id"] == pid:
            return p
    return app_data["profiles"][0]


def send_to_ui(event: str, data=None):
    """Send an event + payload to the JavaScript UI."""
    if _window is None:
        return
    payload = json.dumps(data)
    # Use evaluate_js to fire a custom event the JS side listens for
    _window.evaluate_js(f'window._pyEvent({json.dumps(event)}, {payload})')


# ── MIDI callbacks ────────────────────────────────────────────────
def on_midi_connect(port_name: str):
    log.info("MIDI connected: %s", port_name)
    send_to_ui("midi-connected", port_name)
    prof = get_profile(current_profile_id)
    midi_engine.apply_profile(prof.get("pads", {}))


def on_midi_disconnect():
    log.info("MIDI disconnected")
    send_to_ui("midi-disconnected", None)


def on_pad_press(pad_id: str):
    global current_profile_id, toggle_states
    send_to_ui("pad-press-ui", pad_id)

    prof = get_profile(current_profile_id)
    cfg  = prof.get("pads", {}).get(pad_id)
    if not cfg:
        return

    # Profile switch
    if cfg.get("profileSwitch"):
        target = next((p for p in app_data["profiles"]
                       if p["id"] == cfg["profileSwitch"]), None)
        if target:
            current_profile_id = target["id"]
            toggle_states = {}
            send_to_ui("profile-switched", current_profile_id)
            midi_engine.apply_profile(target.get("pads", {}))

    mode = cfg.get("triggerMode", "press")

    if mode == "toggle":
        toggle_states[pad_id] = not toggle_states.get(pad_id, False)
        if not toggle_states[pad_id]:
            return

    if mode == "hold":
        def fire():
            time.sleep(0.4)
            if hold_timers.get(pad_id):
                actions.run_action(cfg)
        t = threading.Thread(target=fire, daemon=True)
        hold_timers[pad_id] = t
        t.start()
        return

    if mode == "release":
        return

    actions.run_action(cfg)


def on_pad_release(pad_id: str):
    hold_timers.pop(pad_id, None)
    prof = get_profile(current_profile_id)
    cfg  = prof.get("pads", {}).get(pad_id)
    if cfg and cfg.get("triggerMode") == "release":
        actions.run_action(cfg)


# ── Python API exposed to JavaScript ─────────────────────────────
class LaunchpadAPI:
    """All methods here are callable from JS via window.pywebview.api.<method>()"""

    # ── Store ──────────────────────────────────────────────────────
    def load_store(self):
        return {"success": True, "data": app_data}

    def save_store(self, data: dict):
        global app_data
        app_data = data
        store.save(data)
        prof = get_profile(current_profile_id)
        midi_engine.apply_profile(prof.get("pads", {}))
        return {"success": True}

    def get_current_profile(self):
        return current_profile_id

    def set_current_profile(self, pid: str):
        global current_profile_id
        current_profile_id = pid
        prof = get_profile(pid)
        midi_engine.apply_profile(prof.get("pads", {}))
        return {"success": True}

    # ── MIDI ───────────────────────────────────────────────────────
    def get_midi_status(self):
        return {"connected": midi_engine.is_connected()}

    # ── OBS ────────────────────────────────────────────────────────
    def obs_connect(self, url: str, password: str):
        ok = actions.obs_connect(url, password)
        return {"success": ok, "connected": ok}

    def obs_disconnect(self):
        actions.obs_disconnect()
        return {"success": True}

    def obs_status(self):
        return {"connected": actions.obs_connected}

    # ── File I/O ───────────────────────────────────────────────────
    def export_profiles(self, json_str: str):
        try:
            save_path = _window.create_file_dialog(
                webview.SAVE_DIALOG,
                save_filename="launchpad_profiles.json",
                file_types=("JSON Files (*.json)",),
            )
            if save_path:
                dest = save_path[0] if isinstance(save_path, (list, tuple)) else save_path
                with open(dest, "w", encoding="utf-8") as f:
                    f.write(json_str)
                return {"success": True, "filePath": dest}
        except Exception as e:
            log.error("Export error: %s", e)
        return {"success": False}

    def import_profiles(self):
        try:
            paths = _window.create_file_dialog(
                webview.OPEN_DIALOG,
                file_types=("JSON Files (*.json)",),
            )
            if paths:
                src = paths[0] if isinstance(paths, (list, tuple)) else paths
                with open(src, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return {"success": True, "data": data}
        except Exception as e:
            log.error("Import error: %s", e)
        return {"success": False}


# ── Bootstrap ─────────────────────────────────────────────────────
def main():
    global _window

    # Wire MIDI callbacks
    midi_engine.on_connect    = on_midi_connect
    midi_engine.on_disconnect = on_midi_disconnect
    midi_engine.on_press      = on_pad_press
    midi_engine.on_release    = on_pad_release
    midi_engine.start()

    api = LaunchpadAPI()

    html_path = os.path.join(os.path.dirname(__file__), "ui", "index.html")

    _window = webview.create_window(
        title="Launchpad MK2 Controller",
        url=f"file://{html_path}",
        js_api=api,
        width=1420,
        height=840,
        min_size=(1100, 680),
        background_color="#0a0a0f",
        text_select=False,
    )

    webview.start(debug=("--dev" in sys.argv))

    # Cleanup on close
    midi_engine.stop()
    actions.obs_disconnect()
    log.info("App closed.")


if __name__ == "__main__":
    main()
