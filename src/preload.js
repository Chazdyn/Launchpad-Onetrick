'use strict';
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  // Pad events (renderer -> main -> action execution)
  padPressed:  (id) => ipcRenderer.invoke('pad-pressed', id),
  padReleased: (id) => ipcRenderer.invoke('pad-released', id),

  // Store
  saveStore:         (data) => ipcRenderer.invoke('save-store', data),
  loadStore:         ()     => ipcRenderer.invoke('load-store'),
  getCurrentProfile: ()     => ipcRenderer.invoke('get-current-profile'),
  setCurrentProfile: (id)   => ipcRenderer.invoke('set-current-profile', id),

  // OBS
  obsConnect:    (cfg) => ipcRenderer.invoke('obs-connect', cfg),
  obsDisconnect: ()    => ipcRenderer.invoke('obs-disconnect'),
  obsStatus:     ()    => ipcRenderer.invoke('obs-status'),

  // File I/O
  exportProfiles: (json) => ipcRenderer.invoke('export-profiles', json),
  importProfiles: ()     => ipcRenderer.invoke('import-profiles'),

  // Main -> renderer events
  on: (ch, fn) => ipcRenderer.on(ch, (_, v) => fn(v)),

  platform: process.platform,
});
