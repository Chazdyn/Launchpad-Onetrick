'use strict';

/**
 * midiEngine.js  (main process side)
 *
 * We do NOT use any native MIDI npm package.
 * Instead we use the Web MIDI API built into Chromium/Electron.
 * The renderer calls navigator.requestMIDIAccess() and forwards
 * messages to main via IPC. Main sends lighting commands back
 * to the renderer which forwards them to the MIDI output.
 *
 * This file just holds state and the note map — actual MIDI I/O
 * lives in renderer/midi.js.
 */

const { NOTE_TO_PAD, PAD_TO_NOTE, CC_PADS } = require('./midiMap');

module.exports = { NOTE_TO_PAD, PAD_TO_NOTE, CC_PADS };
