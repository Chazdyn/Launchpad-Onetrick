'use strict';

const { app, BrowserWindow, ipcMain, dialog, Menu, shell } = require('electron');
const path    = require('path');
const store   = require('./store');
const actions = require('./actions/actionExecutor');

const isDev = process.argv.includes('--dev');

let mainWindow = null;
let appData    = store.load();
let currentProfileId = appData.profiles[0]?.id || 'p1';
let toggleStates = {};
let holdTimers   = {};

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1420, height: 840, minWidth: 1100, minHeight: 680,
    backgroundColor: '#0a0a0f',
    icon: path.join(__dirname, '..', 'assets', 'icon.png'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    show: false,
  });
  mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    if (isDev) mainWindow.webContents.openDevTools();
  });
  mainWindow.on('closed', () => { mainWindow = null; });
}

function send(ch, data) {
  if (mainWindow && !mainWindow.isDestroyed())
    mainWindow.webContents.send(ch, data);
}

function getProfile(id) {
  return appData.profiles.find(p => p.id === id) || appData.profiles[0];
}

// ─── Called by renderer when a hardware pad is pressed ───────────
ipcMain.handle('pad-pressed', async (_, padId) => {
  send('pad-press-ui', padId);
  const prof = getProfile(currentProfileId);
  const cfg  = (prof?.pads || {})[padId];
  if (!cfg) return;

  // Profile switch
  if (cfg.profileSwitch) {
    const target = appData.profiles.find(p => p.id === cfg.profileSwitch);
    if (target) {
      currentProfileId = target.id;
      toggleStates = {};
      send('profile-switched', currentProfileId);
      send('apply-lighting', target.pads || {});
    }
  }

  const mode = cfg.triggerMode || 'press';
  if (mode === 'toggle') {
    const on = toggleStates[padId] = !toggleStates[padId];
    if (!on) return;
  }
  if (mode === 'hold') {
    holdTimers[padId] = setTimeout(() => actions.runAction(cfg), 400);
    return;
  }
  if (mode === 'release') return;
  await actions.runAction(cfg);
});

ipcMain.handle('pad-released', (_, padId) => {
  if (holdTimers[padId]) { clearTimeout(holdTimers[padId]); delete holdTimers[padId]; }
  const prof = getProfile(currentProfileId);
  const cfg  = (prof?.pads || {})[padId];
  if (cfg?.triggerMode === 'release') actions.runAction(cfg);
});

// ─── Store IPC ────────────────────────────────────────────────────
ipcMain.handle('save-store', (_, data) => {
  appData = data;
  store.save(data);
  send('apply-lighting', getProfile(currentProfileId)?.pads || {});
  return { success: true };
});

ipcMain.handle('load-store', () => ({ success: true, data: appData }));

ipcMain.handle('get-current-profile', () => currentProfileId);

ipcMain.handle('set-current-profile', (_, id) => {
  currentProfileId = id;
  send('apply-lighting', getProfile(id)?.pads || {});
  return { success: true };
});

// ─── OBS IPC ──────────────────────────────────────────────────────
ipcMain.handle('obs-connect',    async (_, cfg) => ({ success: await actions.obsConnect(cfg.url, cfg.password), connected: actions.obsConnected }));
ipcMain.handle('obs-disconnect', async ()       => { await actions.obsDisconnect(); return { success: true }; });
ipcMain.handle('obs-status',     ()             => ({ connected: actions.obsConnected }));

// ─── File dialogs ─────────────────────────────────────────────────
ipcMain.handle('export-profiles', async (_, json) => {
  const { filePath, canceled } = await dialog.showSaveDialog(mainWindow, {
    title: 'Export Profiles', defaultPath: 'launchpad_profiles.json',
    filters: [{ name: 'JSON', extensions: ['json'] }],
  });
  if (canceled || !filePath) return { success: false };
  require('fs').writeFileSync(filePath, json, 'utf8');
  return { success: true, filePath };
});

ipcMain.handle('import-profiles', async () => {
  const { filePaths, canceled } = await dialog.showOpenDialog(mainWindow, {
    title: 'Import Profiles', filters: [{ name: 'JSON', extensions: ['json'] }],
    properties: ['openFile'],
  });
  if (canceled || !filePaths.length) return { success: false };
  try {
    const content = require('fs').readFileSync(filePaths[0], 'utf8');
    return { success: true, data: JSON.parse(content) };
  } catch { return { success: false }; }
});

// ─── MIDI permission for Web MIDI API ────────────────────────────
app.commandLine.appendSwitch('enable-features', 'WebMIDI');

function buildMenu() {
  const template = [
    { label: 'File', submenu: [
      { label: 'Export Profiles', accelerator: 'CmdOrCtrl+S', click: () => send('menu-export') },
      { label: 'Import Profiles', accelerator: 'CmdOrCtrl+O', click: () => send('menu-import') },
      { type: 'separator' }, { role: 'quit' },
    ]},
    { label: 'Device', submenu: [
      { label: 'Reset Lighting', click: () => send('reset-lighting') },
    ]},
    { label: 'View', submenu: [
      { role: 'reload' }, { role: 'forceReload' }, { type: 'separator' },
      { role: 'resetZoom' }, { role: 'zoomIn' }, { role: 'zoomOut' },
      { type: 'separator' }, { role: 'togglefullscreen' },
      ...(isDev ? [{ type: 'separator' }, { role: 'toggleDevTools' }] : []),
    ]},
  ];
  if (process.platform === 'darwin') {
    template.unshift({ label: app.name, submenu: [{ role: 'about' }, { type: 'separator' }, { role: 'quit' }] });
  }
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

app.whenReady().then(() => { buildMenu(); createWindow(); });
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
