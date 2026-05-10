'use strict';

// ─── Launchpad MK2 note map (mirrors midiMap.js) ─────────────────
const NOTE_TO_PAD = {};
const PAD_TO_NOTE = {};
const CC_PADS = new Set();

[104,105,106,107,108,109,110,111].forEach((cc,i) => {
  NOTE_TO_PAD[`cc:${cc}`] = `T${i+1}`;
  PAD_TO_NOTE[`T${i+1}`]  = cc;
  CC_PADS.add(`T${i+1}`);
});
for (let r=1;r<=8;r++) for (let c=1;c<=8;c++) {
  const note = (81-(r-1)*10)+(c-1);
  const id   = `R${r}C${c}`;
  NOTE_TO_PAD[`note:${note}`] = id;
  PAD_TO_NOTE[id] = note;
}
[89,79,69,59,49,39,29,19].forEach((note,i) => {
  NOTE_TO_PAD[`note:${note}`] = `S${i+1}`;
  PAD_TO_NOTE[`S${i+1}`] = note;
});

// ─── Colour -> MK2 velocity (simplified 16-colour palette) ───────
const HEX_TO_VEL = {
  '#000000':0,'#1e1e30':0,'#ffffff':3,'#ff4466':5,'#ff9933':9,
  '#ffdd33':13,'#aaff33':17,'#39ff8a':21,'#00eeff':37,'#33aaff':41,
  '#6c63ff':45,'#ff44cc':53,'#00ccaa':33,'#ffaa00':14,'#ff6655':84,'#aa88ff':48,
};

function hexToVelocity(hex) {
  if (!hex) return 0;
  const direct = HEX_TO_VEL[hex.toLowerCase()];
  if (direct !== undefined) return direct;
  // Nearest match by RGB distance
  const r=parseInt(hex.slice(1,3),16), g=parseInt(hex.slice(3,5),16), b=parseInt(hex.slice(5,7),16);
  let best=1, bestD=Infinity;
  for (const [h,v] of Object.entries(HEX_TO_VEL)) {
    if (v===0) continue;
    const vr=parseInt(h.slice(1,3),16),vg=parseInt(h.slice(3,5),16),vb=parseInt(h.slice(5,7),16);
    const d=(r-vr)**2+(g-vg)**2+(b-vb)**2;
    if (d<bestD){bestD=d;best=v;}
  }
  return best;
}

// ─── MIDI state ───────────────────────────────────────────────────
let midiAccess  = null;
let inputPort   = null;
let outputPort  = null;
let onConnect    = null;
let onDisconnect = null;
let onPress      = null;
let onRelease    = null;
let scanTimer    = null;

async function init() {
  if (!navigator.requestMIDIAccess) {
    console.warn('[MIDI] Web MIDI API not available');
    return;
  }
  try {
    midiAccess = await navigator.requestMIDIAccess({ sysex: true });
    midiAccess.onstatechange = () => scan();
    scan();
    scanTimer = setInterval(scan, 2000);
  } catch(e) {
    console.warn('[MIDI] requestMIDIAccess failed:', e.message);
  }
}

function scan() {
  if (!midiAccess) return;
  let foundIn=null, foundOut=null;
  for (const port of midiAccess.inputs.values()) {
    if (port.name.toLowerCase().includes('launchpad')) { foundIn=port; break; }
  }
  for (const port of midiAccess.outputs.values()) {
    if (port.name.toLowerCase().includes('launchpad')) { foundOut=port; break; }
  }

  if (foundIn && foundOut) {
    if (inputPort !== foundIn) {
      inputPort  = foundIn;
      outputPort = foundOut;
      inputPort.onmidimessage = handleMessage;
      if (onConnect) onConnect(foundIn.name);
    }
  } else {
    if (inputPort) {
      inputPort  = null;
      outputPort = null;
      if (onDisconnect) onDisconnect();
    }
  }
}

function handleMessage(ev) {
  const [status, data1, data2] = ev.data;
  const type = status & 0xF0;
  let padId = null;
  if (type === 0xB0) padId = NOTE_TO_PAD[`cc:${data1}`];
  else if (type === 0x90 || type === 0x80) padId = NOTE_TO_PAD[`note:${data1}`];
  if (!padId) return;
  if ((type === 0x90 || type === 0xB0) && data2 > 0) { if (onPress)   onPress(padId); }
  else                                                { if (onRelease) onRelease(padId); }
}

// ─── Lighting output ─────────────────────────────────────────────
function sendNote(note, vel, ch=0) {
  if (!outputPort) return;
  outputPort.send([0x90|ch, note, vel]);
}
function sendCC(cc, val, ch=0) {
  if (!outputPort) return;
  outputPort.send([0xB0|ch, cc, val]);
}

function setPadColor(padId, hex) {
  const vel  = hexToVelocity(hex);
  const note = PAD_TO_NOTE[padId];
  if (note === undefined) return;
  CC_PADS.has(padId) ? sendCC(note, vel) : sendNote(note, vel);
}

function clearAll() {
  for (const [id, note] of Object.entries(PAD_TO_NOTE)) {
    CC_PADS.has(id) ? sendCC(note, 0) : sendNote(note, 0);
  }
}

function applyProfile(pads) {
  clearAll();
  for (const [padId, cfg] of Object.entries(pads||{})) {
    if (cfg.color) setPadColor(padId, cfg.color);
  }
}

function isConnected() { return outputPort !== null; }

const MidiEngine = {
  init, scan, isConnected, applyProfile, setPadColor, clearAll,
  set onConnect(fn)    { onConnect=fn; },
  set onDisconnect(fn) { onDisconnect=fn; },
  set onPress(fn)      { onPress=fn; },
  set onRelease(fn)    { onRelease=fn; },
};

window.MidiEngine = MidiEngine;
