'use strict';

const NOTE_TO_PAD = {};
const PAD_TO_NOTE = {};
const CC_PADS = new Set();

// Top row: CC 104-111
[104,105,106,107,108,109,110,111].forEach((cc, i) => {
  const id = `T${i+1}`;
  NOTE_TO_PAD[`cc:${cc}`] = id;
  PAD_TO_NOTE[id] = cc;
  CC_PADS.add(id);
});

// Grid: R1=81-88 down to R8=11-18
for (let row = 1; row <= 8; row++) {
  for (let col = 1; col <= 8; col++) {
    const note = (81 - (row-1)*10) + (col-1);
    const id   = `R${row}C${col}`;
    NOTE_TO_PAD[`note:${note}`] = id;
    PAD_TO_NOTE[id] = note;
  }
}

// Scene buttons right column: 89,79,69,59,49,39,29,19
[89,79,69,59,49,39,29,19].forEach((note, i) => {
  const id = `S${i+1}`;
  NOTE_TO_PAD[`note:${note}`] = id;
  PAD_TO_NOTE[id] = note;
});

module.exports = { NOTE_TO_PAD, PAD_TO_NOTE, CC_PADS };
