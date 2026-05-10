'use strict';

// ═══════════════════════════════════════════════
//  CONSTANTS
// ═══════════════════════════════════════════════
const COLORS = [
  { n: 'Off',      h: '#000000' }, { n: 'White',    h: '#ffffff' },
  { n: 'Red',      h: '#ff4466' }, { n: 'Orange',   h: '#ff9933' },
  { n: 'Yellow',   h: '#ffdd33' }, { n: 'Lime',     h: '#aaff33' },
  { n: 'Green',    h: '#39ff8a' }, { n: 'Cyan',     h: '#00eeff' },
  { n: 'Blue',     h: '#33aaff' }, { n: 'Purple',   h: '#6c63ff' },
  { n: 'Pink',     h: '#ff44cc' }, { n: 'Magenta',  h: '#ff00ff' },
  { n: 'Teal',     h: '#00ccaa' }, { n: 'Gold',     h: '#ffaa00' },
  { n: 'Coral',    h: '#ff6655' }, { n: 'Lavender', h: '#aa88ff' },
];

const PROF_COLORS = ['#6c63ff','#39ff8a','#33aaff','#ff4466','#ff9933','#ff44cc','#00ccaa','#ffdd33','#aa88ff','#ff6655'];

const TOP_BTNS  = [{id:'T1',l:'UP'},{id:'T2',l:'DOWN'},{id:'T3',l:'LEFT'},{id:'T4',l:'RIGHT'},{id:'T5',l:'SESSION'},{id:'T6',l:'USER 1'},{id:'T7',l:'USER 2'},{id:'T8',l:'MIXER'}];
const SCENE_BTNS = ['S1','S2','S3','S4','S5','S6','S7','S8'];

// ═══════════════════════════════════════════════
//  STATE
// ═══════════════════════════════════════════════
let appData = {
  version: 2,
  obsConfig: { url: 'ws://127.0.0.1:4455', password: '' },
  profiles: [{ id: 'p1', name: 'Default', color: '#6c63ff', pads: {}, lightMode: 'static', boardColor: '#6c63ff' }],
};
let currentProfileId = 'p1';
let selectedPad   = null;
let currentActType = 'hotkey';
let currentTrigger = 'press';
let lightAnim      = null;
let midiConnected  = false;
let obsConnected   = false;
let newProfColor   = PROF_COLORS[0];
let renamingId     = null;
let deletingId     = null;
let profSeq        = 2;
let saveTimer      = null;

// ═══════════════════════════════════════════════
//  HELPERS
// ═══════════════════════════════════════════════
const curProf   = () => appData.profiles.find(p => p.id === currentProfileId) || appData.profiles[0];
const getConfig = (id) => (curProf().pads || {})[id] || {};
const setConfig = (id, cfg) => { if (!curProf().pads) curProf().pads = {}; curProf().pads[id] = cfg; };
const delConfig = (id) => { delete curProf().pads[id]; };
const getAllIds  = () => {
  const ids = [];
  for (let r = 1; r <= 8; r++) for (let c = 1; c <= 8; c++) ids.push(`R${r}C${c}`);
  TOP_BTNS.forEach(b => ids.push(b.id));
  SCENE_BTNS.forEach(s => ids.push(s));
  return ids;
};

function hsl(h, s, l) { return `hsl(${h},${s}%,${l}%)`; }

function showToast(msg, type = 'info') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show' + (type === 'error' ? ' toast-error' : type === 'success' ? ' toast-success' : '');
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove('show'), 2800);
}

function setLastAct(msg) { document.getElementById('lastAct').textContent = msg; }

function scheduleAutosave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(doSave, 800);
}

async function doSave() {
  if (!window.api) return;
  await window.api.saveStore(appData);
  document.getElementById('saveStatus').textContent = 'Saved ✓';
  setTimeout(() => { document.getElementById('saveStatus').textContent = 'Auto-save on'; }, 2000);
}

// ═══════════════════════════════════════════════
//  MIDI STATUS
// ═══════════════════════════════════════════════
function setMidiConnected(name) {
  midiConnected = true;
  const dot   = document.getElementById('connDot');
  const label = document.getElementById('connLabel');
  dot.style.background = '#39ff8a';
  dot.style.opacity    = '1';
  label.textContent    = name ? `CONNECTED: ${name}` : 'CONNECTED';
  label.style.color    = '#39ff8a';
  showToast('🎹 Launchpad connected: ' + (name || ''), 'success');
}

function setMidiDisconnected() {
  midiConnected = false;
  const dot   = document.getElementById('connDot');
  const label = document.getElementById('connLabel');
  dot.style.background = '#ff4466';
  label.textContent    = 'NOT CONNECTED';
  label.style.color    = 'var(--text3)';
}

// ═══════════════════════════════════════════════
//  LAUNCHPAD BUILD
// ═══════════════════════════════════════════════
function buildLaunchpad() {
  const lp = document.getElementById('launchpad');
  while (lp.children.length > 1) lp.removeChild(lp.lastChild);

  const topRow = document.createElement('div'); topRow.className = 'lp-top';
  TOP_BTNS.forEach(b => {
    const el = document.createElement('div');
    el.className = 'btn-round'; el.id = 'pad-' + b.id;
    el.onclick = () => selectPad(b.id, b.l);
    topRow.appendChild(el);
  });
  lp.appendChild(topRow);

  const ga = document.createElement('div'); ga.className = 'lp-grid-area';
  const g  = document.createElement('div'); g.className  = 'lp-grid';
  for (let r = 1; r <= 8; r++) {
    const row = document.createElement('div'); row.className = 'lp-row';
    const rl  = document.createElement('div'); rl.className  = 'row-lbl'; rl.textContent = 'R' + r;
    row.appendChild(rl);
    for (let c = 1; c <= 8; c++) {
      const id  = `R${r}C${c}`;
      const pad = document.createElement('div');
      pad.className = 'pad'; pad.id = 'pad-' + id;
      pad.onclick = () => selectPad(id, `Row ${r}, Col ${c}`);
      row.appendChild(pad);
    }
    g.appendChild(row);
  }
  ga.appendChild(g);

  const rc = document.createElement('div'); rc.className = 'lp-right';
  SCENE_BTNS.forEach((s, i) => {
    const el = document.createElement('div');
    el.className = 'btn-round'; el.id = 'pad-' + s;
    el.onclick = () => selectPad(s, `Scene ${i + 1}`);
    rc.appendChild(el);
  });
  ga.appendChild(rc); lp.appendChild(ga);
}

// ═══════════════════════════════════════════════
//  PAD RENDERING
// ═══════════════════════════════════════════════
function renderPad(id) {
  const el = document.getElementById('pad-' + id); if (!el) return;
  const cfg     = getConfig(id);
  const isRound = el.classList.contains('btn-round');
  el.innerHTML  = '';
  const wasSel  = el.classList.contains('sel');
  el.className  = (isRound ? 'btn-round' : 'pad') + (wasSel ? ' sel' : '') + (cfg.profileSwitch ? ' ps-pad' : '');

  if (cfg.profileSwitch) {
    const ov = document.createElement('div'); ov.className = 'ps-overlay';
    const tp = appData.profiles.find(p => p.id === cfg.profileSwitch);
    ov.style.background = tp ? tp.color : '#ff9933';
    el.appendChild(ov);
  }
  if (cfg.icon) {
    const ic = document.createElement('div'); ic.className = 'pad-icon'; ic.textContent = cfg.icon; el.appendChild(ic);
  }
  const lb = document.createElement('div');
  lb.className  = isRound ? 'btn-round-lbl' : (cfg.label ? 'pad-name' : 'pad-lbl');
  lb.textContent = cfg.label || id;
  el.appendChild(lb);

  if (cfg.color) { el.style.background = cfg.color; el.style.boxShadow = `0 0 8px ${cfg.color}44`; }
  else           { el.style.background = ''; el.style.boxShadow = ''; }
}

function renderAllPads() { getAllIds().forEach(id => renderPad(id)); applyLightMode(); }

// ═══════════════════════════════════════════════
//  HARDWARE PAD PRESS VISUAL FEEDBACK
// ═══════════════════════════════════════════════
function flashPadUI(padId) {
  const el = document.getElementById('pad-' + padId); if (!el) return;
  el.classList.add('hw-press');
  setTimeout(() => el.classList.remove('hw-press'), 120);
}

// ═══════════════════════════════════════════════
//  PAD SELECTION
// ═══════════════════════════════════════════════
function selectPad(id, name) {
  if (selectedPad) {
    const o = document.getElementById('pad-' + selectedPad);
    if (o) o.classList.remove('sel');
  }
  selectedPad = id;
  const el = document.getElementById('pad-' + id); if (el) el.classList.add('sel');
  document.getElementById('selInfo').textContent  = `Selected: ${id} — ${name}`;
  document.getElementById('dKeyId').textContent   = id;
  document.getElementById('dKeyName').textContent = name;
  document.getElementById('dEmpty').style.display = 'none';
  document.getElementById('dForm').style.display  = 'block';
  const cfg = getConfig(id);
  document.getElementById('kLabel').value       = cfg.label     || '';
  document.getElementById('kIcon').value        = cfg.icon      || '';
  document.getElementById('kNotes').value       = cfg.notes     || '';
  document.getElementById('kActType').value     = cfg.actionType|| '';
  document.getElementById('kActParamVal').value = cfg.actionParam|| '';
  document.getElementById('kMediaCmd').value    = cfg.mediaCmd  || 'Play/Pause';
  document.getElementById('kTriggerMode').value = cfg.triggerMode|| 'press';
  updateKActType();
  buildPSSwitchDD(cfg.profileSwitch || '');
  document.querySelectorAll('.kcs').forEach(s => s.classList.toggle('active', s.dataset.color === cfg.color));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.toggle('active', !cfg.color));
}

function closeDetail() {
  if (selectedPad) { const o = document.getElementById('pad-' + selectedPad); if (o) o.classList.remove('sel'); }
  selectedPad = null;
  document.getElementById('selInfo').textContent  = 'No pad selected';
  document.getElementById('dEmpty').style.display = 'flex';
  document.getElementById('dForm').style.display  = 'none';
}

function buildPSSwitchDD(cur) {
  const sel = document.getElementById('psSwitchTarget');
  sel.innerHTML = '<option value="">— None —</option>';
  appData.profiles.forEach(p => {
    if (p.id === currentProfileId) return;
    const o = document.createElement('option'); o.value = p.id; o.textContent = p.name;
    if (p.id === cur) o.selected = true;
    sel.appendChild(o);
  });
  sel.value = cur || '';
}

// ═══════════════════════════════════════════════
//  KEY COLOR PICKER
// ═══════════════════════════════════════════════
function buildKCPicker() {
  const p = document.getElementById('kcPicker'); p.innerHTML = '';
  const none = document.createElement('div');
  none.className = 'kc-none active'; none.textContent = '✕'; none.title = 'None';
  none.onclick = () => selKeyColor(null); p.appendChild(none);
  COLORS.slice(1).forEach(c => {
    const s = document.createElement('div');
    s.className = 'kcs'; s.style.background = c.h; s.title = c.n; s.dataset.color = c.h;
    s.onclick = () => selKeyColor(c.h); p.appendChild(s);
  });
}

function selKeyColor(hex) {
  document.querySelectorAll('.kcs').forEach(s => s.classList.toggle('active', s.dataset.color === hex));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.toggle('active', !hex));
  if (!selectedPad) return;
  const cfg = { ...getConfig(selectedPad) };
  if (hex) cfg.color = hex; else delete cfg.color;
  setConfig(selectedPad, cfg);
  renderPad(selectedPad);
  const el = document.getElementById('pad-' + selectedPad); if (el) el.classList.add('sel');
  applyLightMode(); updateOverrideList(); updateCounts(); scheduleAutosave();
}

// ═══════════════════════════════════════════════
//  APPLY / CLEAR KEY CONFIG
// ═══════════════════════════════════════════════
function applyKeyConfig() {
  if (!selectedPad) { showToast('Select a pad first'); return; }
  const cfg = { ...getConfig(selectedPad) };
  cfg.label       = document.getElementById('kLabel').value.trim();
  cfg.icon        = document.getElementById('kIcon').value.trim();
  cfg.notes       = document.getElementById('kNotes').value.trim();
  cfg.actionType  = document.getElementById('kActType').value;
  cfg.actionParam = document.getElementById('kActParamVal').value.trim();
  cfg.mediaCmd    = document.getElementById('kMediaCmd').value;
  cfg.triggerMode = document.getElementById('kTriggerMode').value;
  cfg.profileSwitch = document.getElementById('psSwitchTarget').value || null;
  setConfig(selectedPad, cfg);
  renderPad(selectedPad);
  const el = document.getElementById('pad-' + selectedPad); if (el) el.classList.add('sel');
  applyLightMode(); updateCounts(); scheduleAutosave();
  showToast(`✓ ${selectedPad} configured`, 'success'); setLastAct('Configured ' + selectedPad);
}

function clearKeyConfig() {
  if (!selectedPad) return;
  delConfig(selectedPad); renderPad(selectedPad);
  const el = document.getElementById('pad-' + selectedPad); if (el) el.classList.add('sel');
  ['kLabel','kIcon','kNotes','kActParamVal'].forEach(id => document.getElementById(id).value = '');
  document.getElementById('kActType').value  = '';
  document.getElementById('kTriggerMode').value = 'press';
  document.getElementById('psSwitchTarget').value = '';
  document.querySelectorAll('.kcs').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.add('active'));
  applyLightMode(); updateOverrideList(); updateCounts(); scheduleAutosave();
  showToast('Cleared ' + selectedPad);
}

function updateKActType() {
  const t = document.getElementById('kActType').value;
  const pg = document.getElementById('kActParam'), mg = document.getElementById('kMediaGroup');
  const pl = document.getElementById('kActParamLbl');
  mg.style.display = 'none'; pg.style.display = 'none';
  const map = {
    hotkey: 'Hotkey (e.g. Ctrl+Shift+S)',
    launch: 'App path or .exe',
    url:    'URL',
    text:   'Text to type',
    midi:   'MIDI Note (e.g. C4 / 60)',
    scene:  'OBS Scene name',
    obs_mute:   'OBS Source name',
    obs_stream: '',
    obs_record: '',
    focus_window: 'Window title (partial match)',
    move_window: 'Window title (partial match)',
    powershell: 'PowerShell command',
    discord_mute: '',
    discord_deafen: '',
    delay:  'Delay in ms',
  };
  if (t === 'media') mg.style.display = 'block';
  else if (map[t] !== undefined) {
    if (map[t]) { pg.style.display = 'block'; pl.textContent = map[t]; }
  }
}

// ═══════════════════════════════════════════════
//  PROFILES
// ═══════════════════════════════════════════════
function renderProfileBar() {
  const bar = document.getElementById('profileBar'); bar.innerHTML = '';
  appData.profiles.forEach(p => {
    const chip = document.createElement('div');
    chip.className = 'profile-chip' + (p.id === currentProfileId ? ' active' : '');
    chip.style.borderColor = p.id === currentProfileId ? p.color : '';
    chip.innerHTML = `<div class="pdot" style="background:${p.color}"></div><span>${p.name}</span>`;
    chip.onclick = (e) => { if (!e.target.classList.contains('pdel')) switchProfile(p.id); };
    if (appData.profiles.length > 1) {
      const d = document.createElement('span'); d.className = 'pdel'; d.textContent = '✕';
      d.onclick = (e) => { e.stopPropagation(); openDeleteModal(p.id); };
      chip.appendChild(d);
    }
    bar.appendChild(chip);
  });
  const add = document.createElement('button'); add.className = 'profile-add'; add.textContent = '+ Add Profile';
  add.onclick = openNewProfileModal; bar.appendChild(add);
}

function renderProfileSidebar() {
  const el = document.getElementById('profileListSidebar'); el.innerHTML = '';
  appData.profiles.forEach(p => {
    const row = document.createElement('div'); row.className = 'prof-row';
    if (p.id === currentProfileId) row.style.borderColor = p.color;
    const isCur = p.id === currentProfileId;
    row.innerHTML =
      `<div class="prof-dot" style="background:${p.color}"></div>`
      + `<span class="prof-name${isCur ? ' active-name' : ''}">${p.name}</span>`
      + (isCur ? '<span class="badge badge-purple" style="font-size:8px">Active</span>' : '')
      + `<button class="prof-action-btn" onclick="openRenameModal('${p.id}')">✏️</button>`
      + (isCur ? '' : `<button class="prof-action-btn" onclick="switchProfile('${p.id}')">→</button>`);
    el.appendChild(row);
  });
}

async function switchProfile(id) {
  if (id === currentProfileId) return;
  currentProfileId = id;
  closeDetail();
  if (lightAnim) { clearInterval(lightAnim); lightAnim = null; }
  if (window.api) await window.api.setCurrentProfile(id);
  renderProfileBar(); renderProfileSidebar(); renderAllPads();
  selLightMode(curProf().lightMode || 'static', true);
  updateCounts(); scheduleAutosave();
  showToast(`Switched to "${curProf().name}"`, 'success');
}

function openNewProfileModal() {
  newProfColor = PROF_COLORS[appData.profiles.length % PROF_COLORS.length];
  document.getElementById('newProfName').value = '';
  document.getElementById('newProfFrom').value = 'blank';
  buildNewProfCP(); openModal('modalNewProfile');
  setTimeout(() => document.getElementById('newProfName').focus(), 80);
}

function buildNewProfCP() {
  const p = document.getElementById('newProfColorPicker'); p.innerHTML = '';
  PROF_COLORS.forEach(c => {
    const s = document.createElement('div');
    s.className = 'csw' + (c === newProfColor ? ' active' : '');
    s.style.background = c;
    s.onclick = () => { newProfColor = c; document.querySelectorAll('#newProfColorPicker .csw').forEach(x => x.classList.remove('active')); s.classList.add('active'); };
    p.appendChild(s);
  });
}

function createProfile() {
  const name = document.getElementById('newProfName').value.trim();
  if (!name) { showToast('Enter a profile name'); return; }
  const id   = 'p' + profSeq++;
  const pads = document.getElementById('newProfFrom').value === 'copy'
    ? JSON.parse(JSON.stringify(curProf().pads || {})) : {};
  appData.profiles.push({ id, name, color: newProfColor, pads, lightMode: 'static', boardColor: newProfColor });
  closeModal('modalNewProfile');
  switchProfile(id);
  showToast(`Profile "${name}" created`, 'success');
}

function openRenameModal(id) {
  renamingId = id;
  const p = appData.profiles.find(x => x.id === id);
  document.getElementById('renameProfVal').value = p ? p.name : '';
  openModal('modalRename');
  setTimeout(() => document.getElementById('renameProfVal').focus(), 80);
}

function confirmRename() {
  const name = document.getElementById('renameProfVal').value.trim();
  if (!name) { showToast('Enter a name'); return; }
  const p = appData.profiles.find(x => x.id === renamingId); if (p) p.name = name;
  closeModal('modalRename');
  renderProfileBar(); renderProfileSidebar(); updateCounts(); scheduleAutosave();
  showToast(`Renamed to "${name}"`);
}

function openDeleteModal(id) {
  deletingId = id;
  const p = appData.profiles.find(x => x.id === id);
  document.getElementById('deleteProfName').textContent = p ? p.name : '';
  openModal('modalDelete');
}

function confirmDelete() {
  if (appData.profiles.length <= 1) { showToast("Can't delete the last profile"); closeModal('modalDelete'); return; }
  appData.profiles = appData.profiles.filter(p => p.id !== deletingId);
  if (currentProfileId === deletingId) currentProfileId = appData.profiles[0].id;
  closeModal('modalDelete');
  renderProfileBar(); renderProfileSidebar(); renderAllPads(); updateCounts(); scheduleAutosave();
  showToast('Profile deleted');
}

// ═══════════════════════════════════════════════
//  OBS SETTINGS
// ═══════════════════════════════════════════════
async function obsConnectUI() {
  const url = document.getElementById('obsUrl').value.trim() || 'ws://127.0.0.1:4455';
  const pw  = document.getElementById('obsPassword').value;
  appData.obsConfig = { url, password: pw };
  scheduleAutosave();
  if (!window.api) { showToast('OBS: only works in Electron app'); return; }
  showToast('Connecting to OBS…');
  const res = await window.api.obsConnect({ url, password: pw });
  if (res.connected) {
    obsConnected = true;
    document.getElementById('obsStatusDot').style.background = '#39ff8a';
    document.getElementById('obsStatusLabel').textContent = 'Connected';
    showToast('✓ OBS connected', 'success');
  } else {
    obsConnected = false;
    document.getElementById('obsStatusDot').style.background = '#ff4466';
    document.getElementById('obsStatusLabel').textContent = 'Failed';
    showToast('OBS connection failed — check URL/password', 'error');
  }
}

async function obsDisconnectUI() {
  if (window.api) await window.api.obsDisconnect();
  obsConnected = false;
  document.getElementById('obsStatusDot').style.background = '#555';
  document.getElementById('obsStatusLabel').textContent = 'Disconnected';
}

// ═══════════════════════════════════════════════
//  IMPORT / EXPORT
// ═══════════════════════════════════════════════
async function exportProfiles() {
  const json = JSON.stringify(appData, null, 2);
  if (window.api) {
    const res = await window.api.exportProfiles(json);
    if (res.success) showToast('Exported → ' + res.filePath.split(/[\\/]/).pop(), 'success');
  } else {
    const blob = new Blob([json], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = 'launchpad_profiles.json'; document.body.appendChild(a); a.click();
    document.body.removeChild(a); URL.revokeObjectURL(a.href);
  }
}

async function importProfiles() {
  if (!window.api) return;
  const res = await window.api.importProfiles();
  if (!res.success) return;
  try {
    appData = res.data;
    currentProfileId = appData.profiles[0]?.id || 'p1';
    closeDetail(); renderProfileBar(); renderProfileSidebar(); renderAllPads();
    selLightMode(curProf().lightMode || 'static', true);
    // Populate OBS fields
    if (appData.obsConfig) {
      document.getElementById('obsUrl').value      = appData.obsConfig.url      || '';
      document.getElementById('obsPassword').value = appData.obsConfig.password || '';
    }
    updateCounts(); scheduleAutosave();
    showToast(`Imported ${appData.profiles.length} profile(s)`, 'success');
  } catch { showToast('Invalid profile file', 'error'); }
}

// ═══════════════════════════════════════════════
//  LIGHTING
// ═══════════════════════════════════════════════
function selLightMode(mode, silent) {
  curProf().lightMode = mode;
  if (lightAnim) { clearInterval(lightAnim); lightAnim = null; }
  document.querySelectorAll('.lm-btn').forEach(b => b.classList.remove('active'));
  const el = document.getElementById('lm-' + mode); if (el) el.classList.add('active');
  if      (mode === 'rainbow') startRainbow();
  else if (mode === 'pulse')   startPulse();
  else if (mode === 'wave')    startWave();
  else if (mode === 'ripple')  startRipple();
  else                         applyLightMode();
  if (!silent) { setLastAct('Light: ' + mode); scheduleAutosave(); }
}

function applyLightMode() {
  const mode = curProf().lightMode || 'static';
  if (mode !== 'static' && mode !== 'off') return;
  const bc = getBoardColor();
  getAllIds().forEach(id => {
    const el = document.getElementById('pad-' + id); if (!el) return;
    const cfg = getConfig(id);
    if (cfg.color) { el.style.background = cfg.color; el.style.boxShadow = `0 0 8px ${cfg.color}44`; return; }
    el.style.background = mode === 'off' ? '#0c0c18' : bc + '1a';
    el.style.boxShadow  = '';
  });
}

function getBoardColor() { const a = document.querySelector('#boardCP .csw.active'); return a ? a.dataset.color : '#6c63ff'; }

function startRainbow() {
  let t = 0;
  lightAnim = setInterval(() => {
    t = (t + 3) % 360;
    for (let r = 1; r <= 8; r++) for (let c = 1; c <= 8; c++) {
      const id = `R${r}C${c}`; const el = document.getElementById('pad-' + id); if (!el) continue;
      const cfg = getConfig(id); if (cfg.color) { el.style.background = cfg.color; continue; }
      el.style.background = hsl((t + r * 45 + c * 20) % 360, 80, 36); el.style.boxShadow = '';
    }
  }, 55);
}

function startPulse() {
  let t = 0;
  lightAnim = setInterval(() => {
    t += 0.08; const b = Math.round(18 + Math.sin(t) * 16);
    getAllIds().forEach(id => {
      const el = document.getElementById('pad-' + id); if (!el) return;
      const cfg = getConfig(id); if (cfg.color) { el.style.background = cfg.color; return; }
      el.style.background = `hsl(255,60%,${b}%)`; el.style.boxShadow = '';
    });
  }, 42);
}

function startWave() {
  let t = 0;
  lightAnim = setInterval(() => {
    t += 0.14;
    for (let r = 1; r <= 8; r++) for (let c = 1; c <= 8; c++) {
      const id = `R${r}C${c}`; const el = document.getElementById('pad-' + id); if (!el) continue;
      const cfg = getConfig(id); if (cfg.color) { el.style.background = cfg.color; continue; }
      el.style.background = `hsl(210,80%,${Math.round(13 + (Math.sin(t + c * 0.8) + 1) * 18)}%)`; el.style.boxShadow = '';
    }
  }, 42);
}

function startRipple() {
  let t = 0;
  lightAnim = setInterval(() => {
    t += 0.1;
    for (let r = 1; r <= 8; r++) for (let c = 1; c <= 8; c++) {
      const id = `R${r}C${c}`; const el = document.getElementById('pad-' + id); if (!el) continue;
      const cfg = getConfig(id); if (cfg.color) { el.style.background = cfg.color; continue; }
      const d = Math.sqrt((r - 4.5) ** 2 + (c - 4.5) ** 2);
      el.style.background = `hsl(300,70%,${Math.round(13 + (Math.sin(t - d * 0.8) + 1) * 16)}%)`; el.style.boxShadow = '';
    }
  }, 42);
}

function buildBoardCP() {
  const p = document.getElementById('boardCP'); p.innerHTML = '';
  COLORS.forEach((c, i) => {
    const s = document.createElement('div');
    s.className = 'csw' + (i === 9 ? ' active' : '');
    s.style.background = c.h === '#000000' ? '#2a2a3a' : c.h; s.title = c.n; s.dataset.color = c.h;
    s.onclick = () => {
      document.querySelectorAll('#boardCP .csw').forEach(x => x.classList.remove('active')); s.classList.add('active');
      if ((curProf().lightMode || 'static') === 'static') applyLightMode();
    };
    p.appendChild(s);
  });
}

// ═══════════════════════════════════════════════
//  SIDEBAR TABS
// ═══════════════════════════════════════════════
function switchSideTab(tab) {
  ['actions','lighting','profiles','obs'].forEach(t => {
    document.getElementById('sp-' + t).classList.toggle('active', t === tab);
    document.getElementById('stab-' + t).classList.toggle('active', t === tab);
  });
  if (tab === 'profiles') renderProfileSidebar();
}

function selActType(type) {
  currentActType = type;
  document.querySelectorAll('[data-type]').forEach(b => b.classList.toggle('active', b.dataset.type === type));
}

function selTrigger(t) {
  currentTrigger = t;
  document.querySelectorAll('[data-trig]').forEach(b => b.classList.toggle('active', b.dataset.trig === t));
}

// ═══════════════════════════════════════════════
//  COUNTS
// ═══════════════════════════════════════════════
function updateOverrideList() {
  const list = document.getElementById('overrideList');
  const ov   = Object.entries(curProf().pads || {}).filter(([, c]) => c.color);
  if (!ov.length) { list.innerHTML = '<div class="empty-state"><div class="empty-icon">🔑</div><div class="empty-text">No per-key overrides</div></div>'; return; }
  list.innerHTML = ov.map(([id, cfg]) =>
    `<div style="display:flex;align-items:center;gap:7px;padding:5px 8px;border-radius:6px;background:var(--surface2);border:1px solid var(--border);margin-bottom:4px">`
    + `<div style="width:11px;height:11px;border-radius:3px;background:${cfg.color};flex-shrink:0"></div>`
    + `<span style="font-size:10px;font-family:'JetBrains Mono',monospace;color:var(--accent2)">${id}</span>`
    + `<span style="font-size:10px;color:var(--text3);flex:1">${cfg.label || ''}</span>`
    + `</div>`
  ).join('');
}

function updateCounts() {
  const pads = curProf().pads || {};
  document.getElementById('assignedCount').textContent = Object.keys(pads).length;
  document.getElementById('overrideCount').textContent = Object.values(pads).filter(c => c.color).length;
  document.getElementById('profCount').textContent     = appData.profiles.length;
  updateOverrideList();
}

// ═══════════════════════════════════════════════
//  MODALS
// ═══════════════════════════════════════════════
function openModal(id)  { document.getElementById(id).classList.add('open');    }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// ═══════════════════════════════════════════════
//  KEYBOARD SHORTCUTS
// ═══════════════════════════════════════════════
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { closeDetail(); ['modalNewProfile','modalRename','modalDelete'].forEach(closeModal); }
  if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); exportProfiles(); }
  if ((e.ctrlKey || e.metaKey) && e.key === 'o') { e.preventDefault(); importProfiles(); }
});

document.querySelectorAll('.modal-overlay').forEach(o => {
  o.addEventListener('click', e => { if (e.target === o) o.classList.remove('open'); });
});

// ═══════════════════════════════════════════════
//  ELECTRON BRIDGE
// ═══════════════════════════════════════════════
if (window.api) {
  window.api.onMidiConnected(name  => setMidiConnected(name));
  window.api.onMidiDisconnected(() => setMidiDisconnected());
  window.api.onPadPress(padId  => { flashPadUI(padId); setLastAct('HW press: ' + padId); });
  window.api.onPadRelease(padId => { /* visual release */ });
  window.api.onProfileSwitched(id => {
    currentProfileId = id;
    renderProfileBar(); renderProfileSidebar(); renderAllPads();
    selLightMode(curProf().lightMode || 'static', true);
    updateCounts();
    showToast(`Profile → "${curProf().name}"`, 'success');
  });
  window.api.onMenuExport(() => exportProfiles());
  window.api.onMenuImport(() => importProfiles());
}

// ═══════════════════════════════════════════════
//  INIT
// ═══════════════════════════════════════════════
(async () => {
  buildLaunchpad();
  buildKCPicker();
  buildBoardCP();

  // Load persisted data
  if (window.api) {
    const res = await window.api.loadStore();
    if (res.success && res.data) {
      appData = res.data;
      currentProfileId = appData.profiles[0]?.id || 'p1';
      profSeq = appData.profiles.reduce((max, p) => {
        const n = parseInt(p.id.replace('p', '')) || 0; return Math.max(max, n + 1);
      }, 2);
      if (appData.obsConfig) {
        document.getElementById('obsUrl').value      = appData.obsConfig.url      || '';
        document.getElementById('obsPassword').value = appData.obsConfig.password || '';
      }
    }
    // Check initial MIDI status
    const midiRes = await window.api.getMidiStatus();
    if (midiRes.connected) setMidiConnected('');
    else                   setMidiDisconnected();
  } else {
    setMidiDisconnected();
  }

  renderProfileBar();
  renderAllPads();
  selActType('hotkey');
  selTrigger('press');
  applyLightMode();
  updateCounts();
})();
