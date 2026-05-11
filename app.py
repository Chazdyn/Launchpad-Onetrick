'use strict';

// ── pywebview API bridge ──────────────────────────────────────────
// window.pywebview.api is available once pywebview fires the ready event.
// We queue calls made before it's ready.
let _api = null;
let _apiReadyCallbacks = [];

function getApi() { return _api; }

window.addEventListener('pywebviewready', () => {
  _api = window.pywebview.api;
  _apiReadyCallbacks.forEach(fn => fn(_api));
  _apiReadyCallbacks = [];
  init();
});

function onApiReady(fn) {
  if (_api) fn(_api);
  else _apiReadyCallbacks.push(fn);
}

// Python fires window._pyEvent(event, data) to talk to us
window._pyEvent = function(event, data) {
  switch (event) {
    case 'midi-connected':    setMidiConnected(data);   break;
    case 'midi-disconnected': setMidiDisconnected();    break;
    case 'pad-press-ui':      flashPadUI(data);
                              setLastAct('HW press: ' + data); break;
    case 'profile-switched':
      currentProfileId = data;
      renderProfileBar(); renderProfileSidebar(); renderAllPads();
      selLightMode(curProf().lightMode || 'static', true);
      updateCounts();
      showToast('Profile: "' + curProf().name + '"', 'success');
      break;
    case 'apply-lighting':
      // data = pads dict — push colours to hardware via Python
      break;
    case 'reset-lighting':
      break;
  }
};

// ── Constants ─────────────────────────────────────────────────────
const COLORS = [
  {n:'Off',     h:'#000000'}, {n:'White',   h:'#ffffff'}, {n:'Red',     h:'#ff4466'},
  {n:'Orange',  h:'#ff9933'}, {n:'Yellow',  h:'#ffdd33'}, {n:'Lime',    h:'#aaff33'},
  {n:'Green',   h:'#39ff8a'}, {n:'Cyan',    h:'#00eeff'}, {n:'Blue',    h:'#33aaff'},
  {n:'Purple',  h:'#6c63ff'}, {n:'Pink',    h:'#ff44cc'}, {n:'Magenta', h:'#ff00ff'},
  {n:'Teal',    h:'#00ccaa'}, {n:'Gold',    h:'#ffaa00'}, {n:'Coral',   h:'#ff6655'},
  {n:'Lavender',h:'#aa88ff'},
];
const PROF_COLORS = ['#6c63ff','#39ff8a','#33aaff','#ff4466','#ff9933',
                     '#ff44cc','#00ccaa','#ffdd33','#aa88ff','#ff6655'];
const TOP_BTNS  = [{id:'T1',l:'UP'},{id:'T2',l:'DOWN'},{id:'T3',l:'LEFT'},{id:'T4',l:'RIGHT'},
                   {id:'T5',l:'SESSION'},{id:'T6',l:'USER 1'},{id:'T7',l:'USER 2'},{id:'T8',l:'MIXER'}];
const SCENE_BTNS = ['S1','S2','S3','S4','S5','S6','S7','S8'];

// ── State ─────────────────────────────────────────────────────────
let appData          = { version:2, obsConfig:{url:'ws://127.0.0.1:4455',password:''}, profiles:[{id:'p1',name:'Default',color:'#6c63ff',pads:{},lightMode:'static',boardColor:'#6c63ff'}] };
let currentProfileId = 'p1';
let selectedPad      = null;
let currentActType   = 'hotkey';
let lightAnim        = null;
let newProfColor     = PROF_COLORS[0];
let renamingId       = null;
let deletingId       = null;
let profSeq          = 2;
let saveTimer        = null;

// ── Helpers ───────────────────────────────────────────────────────
const curProf   = () => appData.profiles.find(p => p.id === currentProfileId) || appData.profiles[0];
const getConfig = id => (curProf().pads || {})[id] || {};
const setConfig = (id, cfg) => { if (!curProf().pads) curProf().pads = {}; curProf().pads[id] = cfg; };
const delConfig = id => { delete curProf().pads[id]; };
const getAllIds  = () => {
  const ids = [];
  for (let r=1;r<=8;r++) for (let c=1;c<=8;c++) ids.push(`R${r}C${c}`);
  TOP_BTNS.forEach(b => ids.push(b.id));
  SCENE_BTNS.forEach(s => ids.push(s));
  return ids;
};
const hsl = (h,s,l) => `hsl(${h},${s}%,${l}%)`;

function showToast(msg, type='info') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show' + (type==='error'?' toast-error':type==='success'?' toast-success':'');
  clearTimeout(t._t);
  t._t = setTimeout(() => t.classList.remove('show'), 2600);
}
function setLastAct(msg) { document.getElementById('lastAct').textContent = msg; }

function scheduleAutosave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(doSave, 900);
}
async function doSave() {
  const api = getApi(); if (!api) return;
  await api.save_store(appData);
  document.getElementById('saveStatus').textContent = 'Saved';
  setTimeout(() => { document.getElementById('saveStatus').textContent = 'Auto-save on'; }, 2000);
}

// ── MIDI status ───────────────────────────────────────────────────
function setMidiConnected(name) {
  document.getElementById('connDot').style.background   = '#39ff8a';
  document.getElementById('connLabel').textContent      = name ? `CONNECTED: ${name}` : 'CONNECTED';
  document.getElementById('connLabel').style.color      = '#39ff8a';
  showToast('Launchpad connected' + (name ? ': ' + name : ''), 'success');
}
function setMidiDisconnected() {
  document.getElementById('connDot').style.background   = '#ff4466';
  document.getElementById('connLabel').textContent      = 'NOT CONNECTED';
  document.getElementById('connLabel').style.color      = 'var(--text3)';
}

// ── Launchpad grid ────────────────────────────────────────────────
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
  for (let r=1; r<=8; r++) {
    const row = document.createElement('div'); row.className = 'lp-row';
    const rl  = document.createElement('div'); rl.className  = 'row-lbl'; rl.textContent = 'R'+r;
    row.appendChild(rl);
    for (let c=1; c<=8; c++) {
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
  SCENE_BTNS.forEach((s,i) => {
    const el = document.createElement('div'); el.className = 'btn-round'; el.id = 'pad-' + s;
    el.onclick = () => selectPad(s, `Scene ${i+1}`);
    rc.appendChild(el);
  });
  ga.appendChild(rc); lp.appendChild(ga);
}

function renderPad(id) {
  const el = document.getElementById('pad-' + id); if (!el) return;
  const cfg     = getConfig(id);
  const isRound = el.classList.contains('btn-round');
  const wasSel  = el.classList.contains('sel');
  el.innerHTML  = '';
  el.className  = (isRound ? 'btn-round' : 'pad') + (wasSel?' sel':'') + (cfg.profileSwitch?' ps-pad':'');
  if (cfg.profileSwitch) {
    const ov = document.createElement('div'); ov.className = 'ps-overlay';
    const tp = appData.profiles.find(p => p.id === cfg.profileSwitch);
    ov.style.background = tp ? tp.color : '#ff9933';
    el.appendChild(ov);
  }
  if (cfg.icon) { const ic = document.createElement('div'); ic.className='pad-icon'; ic.textContent=cfg.icon; el.appendChild(ic); }
  const lb = document.createElement('div');
  lb.className  = isRound ? 'btn-round-lbl' : (cfg.label ? 'pad-name' : 'pad-lbl');
  lb.textContent = cfg.label || id;
  el.appendChild(lb);
  if (cfg.color) { el.style.background = cfg.color; el.style.boxShadow = `0 0 8px ${cfg.color}44`; }
  else           { el.style.background = ''; el.style.boxShadow = ''; }
}
function renderAllPads() { getAllIds().forEach(id => renderPad(id)); applyLightMode(); }

function flashPadUI(padId) {
  const el = document.getElementById('pad-' + padId); if (!el) return;
  el.classList.add('hw-press');
  setTimeout(() => el.classList.remove('hw-press'), 130);
}

// ── Pad selection ─────────────────────────────────────────────────
function selectPad(id, name) {
  if (selectedPad) { const o=document.getElementById('pad-'+selectedPad); if(o) o.classList.remove('sel'); }
  selectedPad = id;
  const el = document.getElementById('pad-'+id); if (el) el.classList.add('sel');
  document.getElementById('selInfo').textContent  = `Selected: ${id} — ${name}`;
  document.getElementById('dKeyId').textContent   = id;
  document.getElementById('dKeyName').textContent = name;
  document.getElementById('dEmpty').style.display = 'none';
  document.getElementById('dForm').style.display  = 'block';
  const cfg = getConfig(id);
  document.getElementById('kLabel').value       = cfg.label      || '';
  document.getElementById('kIcon').value        = cfg.icon       || '';
  document.getElementById('kNotes').value       = cfg.notes      || '';
  document.getElementById('kActType').value     = cfg.actionType || '';
  document.getElementById('kActParamVal').value = cfg.actionParam|| '';
  document.getElementById('kMediaCmd').value    = cfg.mediaCmd   || 'Play/Pause';
  document.getElementById('kTriggerMode').value = cfg.triggerMode|| 'press';
  updateKActType();
  buildPSSwitchDD(cfg.profileSwitch || '');
  document.querySelectorAll('.kcs').forEach(s => s.classList.toggle('active', s.dataset.color===cfg.color));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.toggle('active', !cfg.color));
}

function closeDetail() {
  if (selectedPad) { const o=document.getElementById('pad-'+selectedPad); if(o) o.classList.remove('sel'); }
  selectedPad = null;
  document.getElementById('selInfo').textContent  = 'No pad selected';
  document.getElementById('dEmpty').style.display = 'flex';
  document.getElementById('dForm').style.display  = 'none';
}

function buildPSSwitchDD(cur) {
  const sel = document.getElementById('psSwitchTarget');
  sel.innerHTML = '<option value="">-- None --</option>';
  appData.profiles.forEach(p => {
    if (p.id === currentProfileId) return;
    const o = document.createElement('option'); o.value=p.id; o.textContent=p.name;
    if (p.id===cur) o.selected=true;
    sel.appendChild(o);
  });
  sel.value = cur || '';
}

// ── Key colour picker ─────────────────────────────────────────────
function buildKCPicker() {
  const p = document.getElementById('kcPicker'); p.innerHTML='';
  const none = document.createElement('div'); none.className='kc-none active'; none.textContent='X'; none.title='None';
  none.onclick = () => selKeyColor(null); p.appendChild(none);
  COLORS.slice(1).forEach(c => {
    const s = document.createElement('div'); s.className='kcs'; s.style.background=c.h; s.title=c.n; s.dataset.color=c.h;
    s.onclick = () => selKeyColor(c.h); p.appendChild(s);
  });
}

function selKeyColor(hex) {
  document.querySelectorAll('.kcs').forEach(s => s.classList.toggle('active', s.dataset.color===hex));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.toggle('active', !hex));
  if (!selectedPad) return;
  const cfg = {...getConfig(selectedPad)};
  if (hex) cfg.color=hex; else delete cfg.color;
  setConfig(selectedPad, cfg);
  renderPad(selectedPad); const el=document.getElementById('pad-'+selectedPad); if(el) el.classList.add('sel');
  applyLightMode(); updateOverrideList(); updateCounts(); scheduleAutosave();
}

// ── Apply / clear config ──────────────────────────────────────────
function applyKeyConfig() {
  if (!selectedPad) { showToast('Select a pad first'); return; }
  const cfg = {...getConfig(selectedPad)};
  cfg.label        = document.getElementById('kLabel').value.trim();
  cfg.icon         = document.getElementById('kIcon').value.trim();
  cfg.notes        = document.getElementById('kNotes').value.trim();
  cfg.actionType   = document.getElementById('kActType').value;
  cfg.actionParam  = document.getElementById('kActParamVal').value.trim();
  cfg.mediaCmd     = document.getElementById('kMediaCmd').value;
  cfg.triggerMode  = document.getElementById('kTriggerMode').value;
  cfg.profileSwitch = document.getElementById('psSwitchTarget').value || null;
  setConfig(selectedPad, cfg);
  renderPad(selectedPad); const el=document.getElementById('pad-'+selectedPad); if(el) el.classList.add('sel');
  applyLightMode(); updateCounts(); scheduleAutosave();
  showToast(`${selectedPad} configured`, 'success');
}

function clearKeyConfig() {
  if (!selectedPad) return;
  delConfig(selectedPad); renderPad(selectedPad);
  const el=document.getElementById('pad-'+selectedPad); if(el) el.classList.add('sel');
  ['kLabel','kIcon','kNotes','kActParamVal'].forEach(id => document.getElementById(id).value='');
  document.getElementById('kActType').value='';
  document.getElementById('kTriggerMode').value='press';
  document.getElementById('psSwitchTarget').value='';
  document.querySelectorAll('.kcs').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.kc-none').forEach(s => s.classList.add('active'));
  applyLightMode(); updateOverrideList(); updateCounts(); scheduleAutosave();
  showToast('Cleared ' + selectedPad);
}

function updateKActType() {
  const t = document.getElementById('kActType').value;
  const pg=document.getElementById('kActParam'), mg=document.getElementById('kMediaGroup');
  const pl=document.getElementById('kActParamLbl');
  mg.style.display='none'; pg.style.display='none';
  const map = {hotkey:'Hotkey (e.g. Ctrl+Shift+S)',launch:'App path or .exe',url:'URL',
               text:'Text to type',scene:'OBS Scene name',obs_mute:'OBS Source name',
               focus_window:'Window title (partial)',move_window:'Window title (partial)',
               powershell:'PowerShell command',delay:'Delay in ms'};
  if (t==='media') mg.style.display='block';
  else if (map[t]) { pg.style.display='block'; pl.textContent=map[t]; }
}

// ── Profiles ──────────────────────────────────────────────────────
function renderProfileBar() {
  const bar=document.getElementById('profileBar'); bar.innerHTML='';
  appData.profiles.forEach(p => {
    const chip=document.createElement('div');
    chip.className='profile-chip'+(p.id===currentProfileId?' active':'');
    chip.style.borderColor=p.id===currentProfileId?p.color:'';
    chip.innerHTML=`<div class="pdot" style="background:${p.color}"></div><span>${p.name}</span>`;
    chip.onclick=e=>{ if(!e.target.classList.contains('pdel')) switchProfile(p.id); };
    if (appData.profiles.length>1) {
      const d=document.createElement('span'); d.className='pdel'; d.textContent='X';
      d.onclick=e=>{ e.stopPropagation(); openDeleteModal(p.id); }; chip.appendChild(d);
    }
    bar.appendChild(chip);
  });
  const add=document.createElement('button'); add.className='profile-add'; add.textContent='+ Add Profile';
  add.onclick=openNewProfileModal; bar.appendChild(add);
}

function renderProfileSidebar() {
  const el=document.getElementById('profileListSidebar'); el.innerHTML='';
  appData.profiles.forEach(p => {
    const row=document.createElement('div'); row.className='prof-row';
    if(p.id===currentProfileId) row.style.borderColor=p.color;
    const isCur=p.id===currentProfileId;
    row.innerHTML=`<div class="prof-dot" style="background:${p.color}"></div>`
      +`<span class="prof-name${isCur?' active-name':''}">${p.name}</span>`
      +(isCur?'<span class="badge badge-purple" style="font-size:8px">Active</span>':'')
      +`<button class="prof-action-btn" onclick="openRenameModal('${p.id}')">edit</button>`
      +(isCur?'':`<button class="prof-action-btn" onclick="switchProfile('${p.id}')">-></button>`);
    el.appendChild(row);
  });
}

async function switchProfile(id) {
  if (id===currentProfileId) return;
  currentProfileId=id;
  closeDetail();
  if(lightAnim){clearInterval(lightAnim);lightAnim=null;}
  const api=getApi(); if(api) await api.set_current_profile(id);
  renderProfileBar(); renderProfileSidebar(); renderAllPads();
  selLightMode(curProf().lightMode||'static', true);
  updateCounts(); scheduleAutosave();
  showToast(`Switched to "${curProf().name}"`, 'success');
}

function openNewProfileModal() {
  newProfColor=PROF_COLORS[appData.profiles.length%PROF_COLORS.length];
  document.getElementById('newProfName').value='';
  document.getElementById('newProfFrom').value='blank';
  buildNewProfCP(); openModal('modalNewProfile');
  setTimeout(()=>document.getElementById('newProfName').focus(), 80);
}
function buildNewProfCP() {
  const p=document.getElementById('newProfColorPicker'); p.innerHTML='';
  PROF_COLORS.forEach(c=>{
    const s=document.createElement('div'); s.className='csw'+(c===newProfColor?' active':''); s.style.background=c;
    s.onclick=()=>{ newProfColor=c; document.querySelectorAll('#newProfColorPicker .csw').forEach(x=>x.classList.remove('active')); s.classList.add('active'); };
    p.appendChild(s);
  });
}
function createProfile() {
  const name=document.getElementById('newProfName').value.trim();
  if(!name){showToast('Enter a profile name'); return;}
  const id='p'+profSeq++;
  const pads=document.getElementById('newProfFrom').value==='copy'?JSON.parse(JSON.stringify(curProf().pads||{})):{};
  appData.profiles.push({id,name,color:newProfColor,pads,lightMode:'static',boardColor:newProfColor});
  closeModal('modalNewProfile'); switchProfile(id); showToast(`Profile "${name}" created`,'success');
}
function openRenameModal(id) {
  renamingId=id; const p=appData.profiles.find(x=>x.id===id);
  document.getElementById('renameProfVal').value=p?p.name:'';
  openModal('modalRename'); setTimeout(()=>document.getElementById('renameProfVal').focus(),80);
}
function confirmRename() {
  const name=document.getElementById('renameProfVal').value.trim(); if(!name){showToast('Enter a name');return;}
  const p=appData.profiles.find(x=>x.id===renamingId); if(p) p.name=name;
  closeModal('modalRename'); renderProfileBar(); renderProfileSidebar(); updateCounts(); scheduleAutosave();
  showToast(`Renamed to "${name}"`);
}
function openDeleteModal(id) {
  deletingId=id; const p=appData.profiles.find(x=>x.id===id);
  document.getElementById('deleteProfName').textContent=p?p.name:''; openModal('modalDelete');
}
function confirmDelete() {
  if(appData.profiles.length<=1){showToast("Can't delete the last profile");closeModal('modalDelete');return;}
  appData.profiles=appData.profiles.filter(p=>p.id!==deletingId);
  if(currentProfileId===deletingId) currentProfileId=appData.profiles[0].id;
  closeModal('modalDelete'); renderProfileBar(); renderProfileSidebar(); renderAllPads(); updateCounts(); scheduleAutosave();
  showToast('Profile deleted');
}

// ── OBS ───────────────────────────────────────────────────────────
async function obsConnectUI() {
  const url=document.getElementById('obsUrl').value.trim()||'ws://127.0.0.1:4455';
  const pw=document.getElementById('obsPassword').value;
  appData.obsConfig={url,password:pw}; scheduleAutosave();
  const api=getApi(); if(!api){showToast('API not ready');return;}
  showToast('Connecting to OBS...');
  const res=await api.obs_connect(url, pw);
  if(res&&res.connected){
    document.getElementById('obsStatusDot').style.background='#39ff8a';
    document.getElementById('obsStatusLabel').textContent='Connected';
    showToast('OBS connected','success');
  } else {
    document.getElementById('obsStatusDot').style.background='#ff4466';
    document.getElementById('obsStatusLabel').textContent='Failed';
    showToast('OBS connection failed','error');
  }
}
async function obsDisconnectUI() {
  const api=getApi(); if(api) await api.obs_disconnect();
  document.getElementById('obsStatusDot').style.background='#555';
  document.getElementById('obsStatusLabel').textContent='Disconnected';
}

// ── Import / Export ───────────────────────────────────────────────
async function exportProfiles() {
  const api=getApi(); if(!api) return;
  const res=await api.export_profiles(JSON.stringify(appData,null,2));
  if(res&&res.success) showToast('Exported: '+res.filePath.split(/[\\/]/).pop(),'success');
}
async function importProfiles() {
  const api=getApi(); if(!api) return;
  const res=await api.import_profiles();
  if(!res||!res.success) return;
  try {
    appData=res.data; currentProfileId=appData.profiles[0]?.id||'p1';
    if(appData.obsConfig){
      document.getElementById('obsUrl').value=appData.obsConfig.url||'';
      document.getElementById('obsPassword').value=appData.obsConfig.password||'';
    }
    closeDetail(); renderProfileBar(); renderProfileSidebar(); renderAllPads();
    selLightMode(curProf().lightMode||'static',true);
    updateCounts(); scheduleAutosave();
    showToast(`Imported ${appData.profiles.length} profile(s)`,'success');
  } catch(e){ showToast('Invalid profile file','error'); }
}

// ── Lighting ──────────────────────────────────────────────────────
function selLightMode(mode, silent) {
  curProf().lightMode=mode;
  if(lightAnim){clearInterval(lightAnim);lightAnim=null;}
  document.querySelectorAll('.lm-btn').forEach(b=>b.classList.remove('active'));
  const el=document.getElementById('lm-'+mode); if(el) el.classList.add('active');
  if(mode==='rainbow') startRainbow();
  else if(mode==='pulse') startPulse();
  else if(mode==='wave') startWave();
  else if(mode==='ripple') startRipple();
  else applyLightMode();
  if(!silent){setLastAct('Light: '+mode);scheduleAutosave();}
}
function applyLightMode() {
  const mode=curProf().lightMode||'static';
  if(mode!=='static'&&mode!=='off') return;
  const bc=getBoardColor();
  getAllIds().forEach(id=>{
    const el=document.getElementById('pad-'+id); if(!el) return;
    const cfg=getConfig(id);
    if(cfg.color){el.style.background=cfg.color;el.style.boxShadow=`0 0 8px ${cfg.color}44`;return;}
    el.style.background=mode==='off'?'#0c0c18':bc+'1a'; el.style.boxShadow='';
  });
}
function getBoardColor(){const a=document.querySelector('#boardCP .csw.active');return a?a.dataset.color:'#6c63ff';}
function startRainbow(){let t=0;lightAnim=setInterval(()=>{t=(t+3)%360;for(let r=1;r<=8;r++)for(let c=1;c<=8;c++){const id=`R${r}C${c}`;const el=document.getElementById('pad-'+id);if(!el)continue;const cfg=getConfig(id);if(cfg.color){el.style.background=cfg.color;continue;}el.style.background=hsl((t+r*45+c*20)%360,80,36);el.style.boxShadow='';}},55);}
function startPulse(){let t=0;lightAnim=setInterval(()=>{t+=0.08;const b=Math.round(18+Math.sin(t)*16);getAllIds().forEach(id=>{const el=document.getElementById('pad-'+id);if(!el)return;const cfg=getConfig(id);if(cfg.color){el.style.background=cfg.color;return;}el.style.background=`hsl(255,60%,${b}%)`;el.style.boxShadow='';});},42);}
function startWave(){let t=0;lightAnim=setInterval(()=>{t+=0.14;for(let r=1;r<=8;r++)for(let c=1;c<=8;c++){const id=`R${r}C${c}`;const el=document.getElementById('pad-'+id);if(!el)continue;const cfg=getConfig(id);if(cfg.color){el.style.background=cfg.color;continue;}el.style.background=`hsl(210,80%,${Math.round(13+(Math.sin(t+c*.8)+1)*18)}%)`;el.style.boxShadow='';}},42);}
function startRipple(){let t=0;lightAnim=setInterval(()=>{t+=0.1;for(let r=1;r<=8;r++)for(let c=1;c<=8;c++){const id=`R${r}C${c}`;const el=document.getElementById('pad-'+id);if(!el)continue;const cfg=getConfig(id);if(cfg.color){el.style.background=cfg.color;continue;}const d=Math.sqrt((r-4.5)**2+(c-4.5)**2);el.style.background=`hsl(300,70%,${Math.round(13+(Math.sin(t-d*.8)+1)*16)}%)`;el.style.boxShadow='';}},42);}
function buildBoardCP(){const p=document.getElementById('boardCP');p.innerHTML='';COLORS.forEach((c,i)=>{const s=document.createElement('div');s.className='csw'+(i===9?' active':'');s.style.background=c.h==='#000000'?'#2a2a3a':c.h;s.title=c.n;s.dataset.color=c.h;s.onclick=()=>{document.querySelectorAll('#boardCP .csw').forEach(x=>x.classList.remove('active'));s.classList.add('active');if((curProf().lightMode||'static')==='static')applyLightMode();};p.appendChild(s);});}

// ── Sidebar tabs ──────────────────────────────────────────────────
function switchSideTab(tab) {
  ['actions','lighting','profiles','obs'].forEach(t=>{
    document.getElementById('sp-'+t).classList.toggle('active',t===tab);
    document.getElementById('stab-'+t).classList.toggle('active',t===tab);
  });
  if(tab==='profiles') renderProfileSidebar();
}
function selActType(type) {
  currentActType=type;
  document.querySelectorAll('[data-type]').forEach(b=>b.classList.toggle('active',b.dataset.type===type));
}

// ── Counts ────────────────────────────────────────────────────────
function updateOverrideList(){
  const list=document.getElementById('overrideList');
  const ov=Object.entries(curProf().pads||{}).filter(([,c])=>c.color);
  if(!ov.length){list.innerHTML='<div class="empty-state"><div class="empty-icon">&#x1F511;</div><div class="empty-text">No per-key overrides</div></div>';return;}
  list.innerHTML=ov.map(([id,cfg])=>`<div style="display:flex;align-items:center;gap:7px;padding:5px 8px;border-radius:6px;background:var(--surface2);border:1px solid var(--border);margin-bottom:4px"><div style="width:11px;height:11px;border-radius:3px;background:${cfg.color};flex-shrink:0"></div><span style="font-size:10px;font-family:'JetBrains Mono',monospace;color:var(--accent2)">${id}</span><span style="font-size:10px;color:var(--text3);flex:1">${cfg.label||''}</span></div>`).join('');
}
function updateCounts(){
  const pads=curProf().pads||{};
  document.getElementById('assignedCount').textContent=Object.keys(pads).length;
  document.getElementById('overrideCount').textContent=Object.values(pads).filter(c=>c.color).length;
  document.getElementById('profCount').textContent=appData.profiles.length;
  updateOverrideList();
}

// ── Modals ────────────────────────────────────────────────────────
function openModal(id){document.getElementById(id).classList.add('open');}
function closeModal(id){document.getElementById(id).classList.remove('open');}

document.addEventListener('keydown', e=>{
  if(e.key==='Escape'){closeDetail();['modalNewProfile','modalRename','modalDelete'].forEach(closeModal);}
  if((e.ctrlKey||e.metaKey)&&e.key==='s'){e.preventDefault();exportProfiles();}
  if((e.ctrlKey||e.metaKey)&&e.key==='o'){e.preventDefault();importProfiles();}
});
document.querySelectorAll('.modal-overlay').forEach(o=>{
  o.addEventListener('click',e=>{if(e.target===o) o.classList.remove('open');});
});

// ── Init ─────────────────────────────────────────────────────────
async function init() {
  buildLaunchpad();
  buildKCPicker();
  buildBoardCP();

  const api = getApi();
  if (api) {
    const res = await api.load_store();
    if (res && res.success && res.data) {
      appData = res.data;
      currentProfileId = appData.profiles[0]?.id || 'p1';
      profSeq = appData.profiles.reduce((mx,p)=>Math.max(mx,(parseInt(p.id.replace('p',''))||0)+1),2);
      if (appData.obsConfig) {
        document.getElementById('obsUrl').value      = appData.obsConfig.url      || '';
        document.getElementById('obsPassword').value = appData.obsConfig.password || '';
      }
    }
    const midi = await api.get_midi_status();
    if (midi && midi.connected) setMidiConnected('');
    else                        setMidiDisconnected();
  } else {
    setMidiDisconnected();
  }

  renderProfileBar();
  renderAllPads();
  selActType('hotkey');
  applyLightMode();
  updateCounts();
}
