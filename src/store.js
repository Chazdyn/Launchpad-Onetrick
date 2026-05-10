'use strict';
const { app } = require('electron');
const path = require('path');
const fs   = require('fs');

const filePath = () => path.join(app.getPath('userData'), 'profiles.json');

const DEFAULT = {
  version: 2,
  obsConfig: { url: 'ws://127.0.0.1:4455', password: '' },
  profiles: [{ id:'p1', name:'Default', color:'#6c63ff', pads:{}, lightMode:'static', boardColor:'#6c63ff' }],
};

function load() {
  try {
    if (!fs.existsSync(filePath())) return JSON.parse(JSON.stringify(DEFAULT));
    return Object.assign({}, DEFAULT, JSON.parse(fs.readFileSync(filePath(),'utf8')));
  } catch { return JSON.parse(JSON.stringify(DEFAULT)); }
}

function save(data) {
  try {
    const dir = path.dirname(filePath());
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(filePath(), JSON.stringify(data, null, 2), 'utf8');
    return true;
  } catch { return false; }
}

module.exports = { load, save };
