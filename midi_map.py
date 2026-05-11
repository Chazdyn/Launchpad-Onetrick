"""
actions.py
All automation actions — no native compiled modules.

Windows: PowerShell (built-in) for hotkeys, media, window management
macOS:   AppleScript / osascript (built-in)
OBS:     obsws-python (pure Python WebSocket client)
URLs/apps: subprocess + os.startfile
"""

import subprocess
import platform
import os
import re
import asyncio
import logging
import threading
from typing import Optional

log = logging.getLogger(__name__)

IS_WIN = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"

# ── OBS ───────────────────────────────────────────────────────────
obs_client = None
obs_connected = False

def obs_connect(url: str = "ws://127.0.0.1:4455", password: str = "") -> bool:
    global obs_client, obs_connected
    try:
        from obsws_python import ReqClient
        host = re.sub(r"^ws://", "", url).split(":")[0]
        port_str = url.split(":")[-1] if ":" in url else "4455"
        port = int(re.sub(r"\D", "", port_str) or "4455")
        obs_client   = ReqClient(host=host, port=port, password=password or "", timeout=5)
        obs_connected = True
        log.info("OBS connected at %s:%s", host, port)
        return True
    except Exception as e:
        obs_connected = False
        log.error("OBS connect failed: %s", e)
        return False

def obs_disconnect():
    global obs_client, obs_connected
    try:
        if obs_client:
            obs_client.base_client.ws.close()
    except Exception:
        pass
    obs_client    = None
    obs_connected = False

def _obs_call(method: str, **kwargs):
    if not obs_connected or not obs_client:
        log.warning("OBS not connected")
        return None
    try:
        return getattr(obs_client, method)(**kwargs)
    except Exception as e:
        log.error("OBS %s error: %s", method, e)
        return None

def obs_switch_scene(scene_name: str):
    _obs_call("set_current_program_scene", scene_name=scene_name)

def obs_toggle_mute(input_name: str):
    _obs_call("toggle_input_mute", input_name=input_name)

def obs_toggle_stream():
    status = _obs_call("get_stream_status")
    if status:
        if status.output_active:
            _obs_call("stop_stream")
        else:
            _obs_call("start_stream")

def obs_toggle_record():
    _obs_call("toggle_record")

# ── PowerShell helper ─────────────────────────────────────────────
def run_ps(script: str) -> str:
    if not IS_WIN:
        return ""
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive",
             "-WindowStyle", "Hidden", "-Command", script],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW if IS_WIN else 0,
        )
        return result.stdout.strip()
    except Exception as e:
        log.debug("PowerShell error: %s", e)
        return ""

# ── AppleScript helper ────────────────────────────────────────────
def run_as(script: str) -> str:
    if not IS_MAC:
        return ""
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=10,
        )
        return result.stdout.strip()
    except Exception as e:
        log.debug("AppleScript error: %s", e)
        return ""

# ── Hotkeys ───────────────────────────────────────────────────────
_SENDKEYS_MAP = {
    "ctrl": "^", "control": "^",
    "alt": "%",
    "shift": "+",
    "win": "{LWIN}", "meta": "{LWIN}", "super": "{LWIN}",
    "cmd": "{LWIN}", "command": "{LWIN}",
}
_SPECIAL_KEYS = {
    "enter": "~", "return": "~",
    "esc": "{ESC}", "escape": "{ESC}",
    "tab": "{TAB}", "backspace": "{BS}",
    "delete": "{DEL}", "del": "{DEL}",
    "up": "{UP}", "down": "{DOWN}", "left": "{LEFT}", "right": "{RIGHT}",
    "home": "{HOME}", "end": "{END}",
    "pageup": "{PGUP}", "pagedown": "{PGDN}",
    "space": " ", "insert": "{INS}",
    "f1":"{F1}","f2":"{F2}","f3":"{F3}","f4":"{F4}",
    "f5":"{F5}","f6":"{F6}","f7":"{F7}","f8":"{F8}",
    "f9":"{F9}","f10":"{F10}","f11":"{F11}","f12":"{F12}",
}

def _to_send_keys(combo: str) -> str:
    parts = [p.strip().lower() for p in combo.split("+")]
    mods  = ""
    key   = ""
    for part in parts:
        if part in _SENDKEYS_MAP:
            mods += _SENDKEYS_MAP[part]
        else:
            key = _SPECIAL_KEYS.get(part, part if len(part) == 1 else "{" + part.upper() + "}")
    return mods + key

def send_hotkey(combo: str):
    if not combo:
        return
    if IS_WIN:
        sk = _to_send_keys(combo)
        sk_escaped = sk.replace('"', '`"')
        run_ps(
            f'Add-Type -AssemblyName System.Windows.Forms; '
            f'[System.Windows.Forms.SendKeys]::SendWait("{sk_escaped}")'
        )
    elif IS_MAC:
        parts = [p.strip().lower() for p in combo.split("+")]
        mods, key = [], ""
        for p in parts:
            if p in ("ctrl", "control"):   mods.append("control down")
            elif p == "alt":               mods.append("option down")
            elif p == "shift":             mods.append("shift down")
            elif p in ("cmd","command","win","meta"): mods.append("command down")
            else: key = p
        using = f' using {{{", ".join(mods)}}}' if mods else ""
        run_as(f'tell application "System Events" to keystroke "{key}"{using}')

# ── Type text ─────────────────────────────────────────────────────
def type_text(text: str):
    if not text:
        return
    if IS_WIN:
        # Escape SendKeys special chars
        escaped = re.sub(r'([+^%~(){}[\]])', r'{\1}', text).replace('"', '`"')
        run_ps(
            f'Add-Type -AssemblyName System.Windows.Forms; '
            f'[System.Windows.Forms.SendKeys]::SendWait("{escaped}")'
        )
    elif IS_MAC:
        safe = text.replace('"', '\\"')
        run_as(f'tell application "System Events" to keystroke "{safe}"')

# ── Media keys ────────────────────────────────────────────────────
_MEDIA_VK = {
    "play/pause":  0xB3,
    "next track":  0xB0,
    "prev track":  0xB1,
    "volume up":   0xAF,
    "volume down": 0xAE,
    "mute":        0xAD,
}

def send_media_key(cmd: str):
    vk = _MEDIA_VK.get(cmd.lower())
    if not vk:
        return
    if IS_WIN:
        run_ps(f'$wsh = New-Object -ComObject WScript.Shell; $wsh.SendKeys([char]{vk})')
    elif IS_MAC:
        _mac_media = {0xB3:"play",0xB0:"next track",0xB1:"previous track",
                      0xAF:"volume up",0xAE:"volume down",0xAD:"mute"}
        run_as(f'tell application "System Events" to key code "{_mac_media.get(vk,"")}"')

# ── Launch app / URL ──────────────────────────────────────────────
def launch_app(path: str):
    if not path:
        return
    if path.startswith("http://") or path.startswith("https://"):
        return open_url(path)
    try:
        if IS_WIN:
            os.startfile(path)
        elif IS_MAC:
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        log.error("launch_app error: %s", e)

def open_url(url: str):
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception as e:
        log.error("open_url error: %s", e)

# ── Window management ─────────────────────────────────────────────
def focus_window(title: str):
    if not title:
        return
    if IS_WIN:
        run_ps(f"""
Add-Type @"
using System; using System.Runtime.InteropServices;
public class WF {{
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
}}
"@
$p = Get-Process | Where-Object {{ $_.MainWindowTitle -like "*{title}*" }} | Select-Object -First 1
if ($p) {{ [WF]::ShowWindow($p.MainWindowHandle, 9); [WF]::SetForegroundWindow($p.MainWindowHandle) }}
""")
    elif IS_MAC:
        run_as(f'tell application "{title}" to activate')

def move_window_to_monitor(title: str, monitor: int = 1):
    if not title or not IS_WIN:
        return
    run_ps(f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class WM {{
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h,int x,int y,int w,int ht,bool r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}}
"@
$screens = [System.Windows.Forms.Screen]::AllScreens
$idx = [Math]::Max(0,[Math]::Min({monitor}-1,$screens.Length-1))
$b = $screens[$idx].Bounds
$p = Get-Process | Where-Object {{ $_.MainWindowTitle -like "*{title}*" }} | Select-Object -First 1
if ($p) {{
  $h = $p.MainWindowHandle
  [WM]::ShowWindow($h,9)
  [WM]::MoveWindow($h,$b.X,$b.Y,$b.Width,$b.Height,$true)
  [WM]::ShowWindow($h,3)
  [WM]::SetForegroundWindow($h)
}}
""")

def run_powershell(script: str):
    return run_ps(script)

# ── Discord ───────────────────────────────────────────────────────
def discord_mute():   send_hotkey("ctrl+shift+m")
def discord_deafen(): send_hotkey("ctrl+shift+d")

# ── Main dispatcher ───────────────────────────────────────────────
def run_action(cfg: dict):
    """Run an action in a background thread so the UI never blocks."""
    t = threading.Thread(target=_run_action_sync, args=(cfg,), daemon=True)
    t.start()

def _run_action_sync(cfg: dict):
    if not cfg or not cfg.get("actionType"):
        return
    action = cfg["actionType"]
    param  = cfg.get("actionParam", "") or ""
    param2 = cfg.get("actionParam2", "")

    try:
        if action == "hotkey":         send_hotkey(param)
        elif action == "media":        send_media_key(cfg.get("mediaCmd", "Play/Pause") or "Play/Pause")
        elif action == "launch":       launch_app(param)
        elif action == "url":          open_url(param)
        elif action == "text":         type_text(param)
        elif action == "scene":        obs_switch_scene(param)
        elif action == "obs_mute":     obs_toggle_mute(param or "Mic/Aux")
        elif action == "obs_stream":   obs_toggle_stream()
        elif action == "obs_record":   obs_toggle_record()
        elif action == "focus_window": focus_window(param)
        elif action == "move_window":  move_window_to_monitor(param, int(param2) if param2 else 1)
        elif action == "powershell":   run_powershell(param)
        elif action == "discord_mute": discord_mute()
        elif action == "discord_deafen": discord_deafen()
        elif action == "delay":
            import time
            time.sleep(float(param) / 1000 if param else 0.5)
        else:
            log.warning("Unknown action type: %s", action)
    except Exception as e:
        log.error("Action %s failed: %s", action, e)
