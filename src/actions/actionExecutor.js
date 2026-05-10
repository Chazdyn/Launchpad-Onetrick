'use strict';

/**
 * actionExecutor.js
 *
 * No native modules whatsoever.
 * All keyboard/hotkey/media actions go through PowerShell (Windows)
 * or osascript (macOS) — both built into the OS.
 *
 * Automation stack:
 *   PowerShell SendKeys / WScript.Shell  -> hotkeys, media, text  (Windows built-in)
 *   PowerShell + Win32 P/Invoke          -> window focus / move   (Windows built-in)
 *   osascript / AppleScript              -> macOS equivalents      (macOS built-in)
 *   open (pure JS)                       -> launch apps / URLs
 *   obs-websocket-js (pure JS)           -> OBS control
 */

const { exec, spawn } = require('child_process');
const os = require('os');

const IS_WIN = os.platform() === 'win32';
const IS_MAC = os.platform() === 'darwin';

let opener = null;
try { opener = require('open'); } catch {}

let OBSWebSocket = null;
let obsWs = null;
let obsConnected = false;
try {
  const obs = require('obs-websocket-js');
  OBSWebSocket = obs.default || obs.OBSWebSocket || obs;
} catch {}

// ─── PowerShell ───────────────────────────────────────────────────
function runPS(script) {
  return new Promise(resolve => {
    if (!IS_WIN) return resolve('');
    const p = spawn('powershell.exe',
      ['-NoProfile','-NonInteractive','-WindowStyle','Hidden','-Command', script],
      { windowsHide: true, stdio: ['ignore','pipe','pipe'] });
    let out = '';
    p.stdout.on('data', d => { out += d; });
    p.on('close', () => resolve(out.trim()));
    p.on('error', () => resolve(''));
  });
}

// ─── AppleScript ──────────────────────────────────────────────────
function runAS(script) {
  return new Promise(resolve => {
    if (!IS_MAC) return resolve('');
    exec(`osascript -e '${script.replace(/'/g,"\\'")}' `,
      (e, out) => resolve(out?.trim() || ''));
  });
}

// ─── Hotkeys via PowerShell SendKeys ─────────────────────────────
// Converts "Ctrl+Shift+S" -> "^+S"  etc.
function toSendKeys(combo) {
  let s = combo.trim();
  // Replace modifier names (case-insensitive)
  s = s.replace(/ctrl\+/gi,    '^');
  s = s.replace(/control\+/gi, '^');
  s = s.replace(/alt\+/gi,     '%');
  s = s.replace(/shift\+/gi,   '+');
  s = s.replace(/win\+/gi,     '{LWIN}');
  s = s.replace(/cmd\+/gi,     '{LWIN}');
  // Multi-char keys need braces
  const SPECIAL = {
    'enter':'~','return':'~','esc':'{ESC}','escape':'{ESC}',
    'tab':'{TAB}','backspace':'{BS}','delete':'{DEL}','del':'{DEL}',
    'up':'{UP}','down':'{DOWN}','left':'{LEFT}','right':'{RIGHT}',
    'home':'{HOME}','end':'{END}','pageup':'{PGUP}','pagedown':'{PGDN}',
    'space':' ','insert':'{INS}','printscreen':'{PRTSC}',
    'f1':'{F1}','f2':'{F2}','f3':'{F3}','f4':'{F4}',
    'f5':'{F5}','f6':'{F6}','f7':'{F7}','f8':'{F8}',
    'f9':'{F9}','f10':'{F10}','f11':'{F11}','f12':'{F12}',
  };
  // Replace the final key part
  const parts  = s.split(/(\^|%|\+(?!\{))/);
  const mods   = parts.slice(0, -1).join('');
  let   key    = parts[parts.length - 1].toLowerCase();
  const mapped = SPECIAL[key];
  if (mapped) key = mapped;
  else if (key.length > 1) key = '{' + key.toUpperCase() + '}';
  return mods + key;
}

async function sendHotkey(combo) {
  if (!combo) return;
  if (IS_WIN) {
    const sk = toSendKeys(combo);
    await runPS(`
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait("${sk.replace(/"/g,'`"')}")
`);
  } else if (IS_MAC) {
    // Build AppleScript keystroke
    const parts = combo.toLowerCase().split('+').map(s => s.trim());
    const mods  = [];
    let key = '';
    for (const p of parts) {
      if (p === 'ctrl' || p === 'control') mods.push('control down');
      else if (p === 'alt')               mods.push('option down');
      else if (p === 'shift')             mods.push('shift down');
      else if (p === 'cmd' || p === 'command' || p === 'win') mods.push('command down');
      else key = p;
    }
    const usingClause = mods.length ? ` using {${mods.join(', ')}}` : '';
    await runAS(`tell application "System Events" to keystroke "${key}"${usingClause}`);
  }
}

async function typeText(text) {
  if (!text) return;
  if (IS_WIN) {
    // Escape special SendKeys chars: +^%~(){}[]
    const escaped = text.replace(/[+^%~(){}[\]]/g, '{$&}').replace(/"/g, '`"');
    await runPS(`
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait("${escaped}")
`);
  } else if (IS_MAC) {
    await runAS(`tell application "System Events" to keystroke "${text.replace(/"/g,'\\"')}"`);
  }
}

// ─── Media keys via WScript.Shell virtual keys ────────────────────
const MEDIA_VK = {
  'play/pause':  0xB3,
  'next track':  0xB0,
  'prev track':  0xB1,
  'volume up':   0xAF,
  'volume down': 0xAE,
  'mute':        0xAD,
};

async function sendMediaKey(cmd) {
  const vk = MEDIA_VK[(cmd||'').toLowerCase()];
  if (!vk) return;
  if (IS_WIN) {
    await runPS(`
$wsh = New-Object -ComObject WScript.Shell
$wsh.SendKeys([char]${vk})
`);
  } else if (IS_MAC) {
    const AS_MAP = {
      0xB3: 'play', 0xB0: 'next track', 0xB1: 'previous track',
      0xAF: 'volume up', 0xAE: 'volume down', 0xAD: 'mute',
    };
    await runAS(`tell application "System Events" to key code ${AS_MAP[vk] || ''}`);
  }
}

// ─── App / URL ────────────────────────────────────────────────────
async function launchApp(p) {
  if (!p) return;
  if (/^https?:\/\//.test(p)) return openUrl(p);
  try {
    if (opener) { await opener(p); return; }
    IS_WIN ? exec(`start "" "${p}"`) : exec(`open "${p}"`);
  } catch(e) { console.error('[launch]', e.message); }
}

async function openUrl(url) {
  try {
    if (opener) { await opener(url); return; }
    IS_WIN ? exec(`start "" "${url}"`) : exec(`open "${url}"`);
  } catch(e) { console.error('[openUrl]', e.message); }
}

// ─── Window management ────────────────────────────────────────────
async function focusWindow(title) {
  if (!title) return;
  if (IS_WIN) {
    await runPS(`
Add-Type @"
using System; using System.Runtime.InteropServices;
public class WF {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
}
"@
$p = Get-Process | Where-Object { $_.MainWindowTitle -like "*${title}*" } | Select-Object -First 1
if ($p) { [WF]::ShowWindow($p.MainWindowHandle, 9); [WF]::SetForegroundWindow($p.MainWindowHandle) }
`);
  } else if (IS_MAC) {
    await runAS(`tell application "${title}" to activate`);
  }
}

async function moveWindowToMonitor(title, monitor) {
  if (!title || !IS_WIN) return;
  const m = parseInt(monitor) || 1;
  await runPS(`
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class WM {
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h,int x,int y,int w,int ht,bool r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}
"@
$screens = [System.Windows.Forms.Screen]::AllScreens
$idx = [Math]::Max(0,[Math]::Min(${m}-1,$screens.Length-1))
$b = $screens[$idx].Bounds
$p = Get-Process | Where-Object { $_.MainWindowTitle -like "*${title}*" } | Select-Object -First 1
if ($p) {
  $h = $p.MainWindowHandle
  [WM]::ShowWindow($h,9)
  [WM]::MoveWindow($h,$b.X,$b.Y,$b.Width,$b.Height,$true)
  [WM]::ShowWindow($h,3)
  [WM]::SetForegroundWindow($h)
}
`);
}

async function runPowerShell(script) { return runPS(script); }

// ─── Discord ──────────────────────────────────────────────────────
async function discordMute()   { await sendHotkey('ctrl+shift+m'); }
async function discordDeafen() { await sendHotkey('ctrl+shift+d'); }

// ─── OBS ──────────────────────────────────────────────────────────
async function obsConnect(url='ws://127.0.0.1:4455', password='') {
  if (!OBSWebSocket) return false;
  try {
    if (obsWs) { try { await obsWs.disconnect(); } catch {} }
    obsWs = new OBSWebSocket();
    await obsWs.connect(url, password||undefined);
    obsConnected = true;
    obsWs.on('ConnectionClosed', () => { obsConnected = false; });
    return true;
  } catch(e) { obsConnected=false; console.error('[OBS]',e.message); return false; }
}
async function obsDisconnect() {
  if (obsWs) { try { await obsWs.disconnect(); } catch {} obsWs=null; }
  obsConnected = false;
}
async function obsCall(m, p={}) {
  if (!obsConnected||!obsWs) return null;
  try { return await obsWs.call(m,p); } catch(e) { console.error('[OBS]',m,e.message); return null; }
}
async function obsSwitchScene(n)  { await obsCall('SetCurrentProgramScene',{sceneName:n}); }
async function obsToggleMute(n)   { await obsCall('ToggleInputMute',{inputName:n}); }
async function obsToggleRecord()  { await obsCall('ToggleRecord'); }
async function obsToggleStream()  {
  const s = await obsCall('GetStreamStatus');
  if (s) s.outputActive ? await obsCall('StopStream') : await obsCall('StartStream');
}

// ─── Dispatcher ───────────────────────────────────────────────────
async function runAction(cfg) {
  if (!cfg?.actionType) return;
  switch (cfg.actionType) {
    case 'hotkey':         await sendHotkey(cfg.actionParam||'');             break;
    case 'media':          await sendMediaKey(cfg.mediaCmd||'Play/Pause');    break;
    case 'launch':         await launchApp(cfg.actionParam||'');              break;
    case 'url':            await openUrl(cfg.actionParam||'');                break;
    case 'text':           await typeText(cfg.actionParam||'');               break;
    case 'scene':          await obsSwitchScene(cfg.actionParam||'');         break;
    case 'obs_mute':       await obsToggleMute(cfg.actionParam||'Mic/Aux');   break;
    case 'obs_stream':     await obsToggleStream();                           break;
    case 'obs_record':     await obsToggleRecord();                           break;
    case 'focus_window':   await focusWindow(cfg.actionParam||'');            break;
    case 'move_window':    await moveWindowToMonitor(cfg.actionParam||'', cfg.actionParam2||1); break;
    case 'powershell':     await runPowerShell(cfg.actionParam||'');          break;
    case 'discord_mute':   await discordMute();                               break;
    case 'discord_deafen': await discordDeafen();                             break;
    case 'delay':          await new Promise(r=>setTimeout(r,parseInt(cfg.actionParam)||500)); break;
    default: console.warn('[action] unknown:',cfg.actionType);
  }
}

module.exports = {
  runAction, obsConnect, obsDisconnect,
  sendHotkey, typeText, sendMediaKey, launchApp, openUrl,
  focusWindow, moveWindowToMonitor, runPowerShell,
  discordMute, discordDeafen,
  get obsConnected() { return obsConnected; },
};
