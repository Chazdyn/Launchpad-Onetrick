<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Launchpad MK2 Controller</title>
  <link rel="stylesheet" href="style.css" />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet" />
</head>
<body>
<div class="app">

  <!-- SIDEBAR -->
  <div class="sidebar">
    <div class="sidebar-header">
      <div class="logo-dot">LP</div>
      <div>
        <div class="sidebar-title">Launchpad MK2</div>
        <div class="sidebar-sub">MIDI CONTROLLER</div>
      </div>
    </div>
    <div class="sidebar-tabs">
      <div class="sidebar-tab active" id="stab-actions"  onclick="switchSideTab('actions')">Actions</div>
      <div class="sidebar-tab"        id="stab-lighting" onclick="switchSideTab('lighting')">Lighting</div>
      <div class="sidebar-tab"        id="stab-profiles" onclick="switchSideTab('profiles')">Profiles</div>
      <div class="sidebar-tab"        id="stab-obs"      onclick="switchSideTab('obs')">OBS</div>
    </div>

    <!-- ACTIONS -->
    <div class="sidebar-content active" id="sp-actions">
      <div class="sec-lbl">Action Type</div>
      <div class="action-grid">
        <div class="act-btn active" onclick="selActType('hotkey')"         data-type="hotkey">         <span class="act-icon">&#x2328;</span><span>Hotkey</span></div>
        <div class="act-btn"        onclick="selActType('media')"          data-type="media">          <span class="act-icon">&#x1F3B5;</span><span>Media</span></div>
        <div class="act-btn"        onclick="selActType('launch')"         data-type="launch">         <span class="act-icon">&#x1F680;</span><span>Launch App</span></div>
        <div class="act-btn"        onclick="selActType('url')"            data-type="url">            <span class="act-icon">&#x1F310;</span><span>Open URL</span></div>
        <div class="act-btn"        onclick="selActType('text')"           data-type="text">           <span class="act-icon">&#x1F4DD;</span><span>Type Text</span></div>
        <div class="act-btn"        onclick="selActType('scene')"          data-type="scene">          <span class="act-icon">&#x1F3AC;</span><span>OBS Scene</span></div>
        <div class="act-btn"        onclick="selActType('obs_mute')"       data-type="obs_mute">       <span class="act-icon">&#x1F507;</span><span>OBS Mute</span></div>
        <div class="act-btn"        onclick="selActType('obs_stream')"     data-type="obs_stream">     <span class="act-icon">&#x1F534;</span><span>Stream</span></div>
        <div class="act-btn"        onclick="selActType('obs_record')"     data-type="obs_record">     <span class="act-icon">&#x23FA;</span><span>Record</span></div>
        <div class="act-btn"        onclick="selActType('focus_window')"   data-type="focus_window">   <span class="act-icon">&#x1FA9F;</span><span>Focus Win</span></div>
        <div class="act-btn"        onclick="selActType('move_window')"    data-type="move_window">    <span class="act-icon">&#x1F5A5;</span><span>Move Win</span></div>
        <div class="act-btn"        onclick="selActType('discord_mute')"   data-type="discord_mute">   <span class="act-icon">&#x1F3AE;</span><span>Disc. Mute</span></div>
        <div class="act-btn"        onclick="selActType('discord_deafen')" data-type="discord_deafen"> <span class="act-icon">&#x1F3AE;</span><span>Disc. Deaf</span></div>
        <div class="act-btn"        onclick="selActType('powershell')"     data-type="powershell">     <span class="act-icon">&#x1F4BB;</span><span>PowerShell</span></div>
        <div class="act-btn"        onclick="selActType('delay')"          data-type="delay">          <span class="act-icon">&#x23F1;</span><span>Delay</span></div>
      </div>
    </div>

    <!-- LIGHTING -->
    <div class="sidebar-content" id="sp-lighting">
      <div class="sec-lbl">Board Effect (UI)</div>
      <div class="lm-grid">
        <div class="lm-btn active" id="lm-static"  onclick="selLightMode('static')"> <div class="li" style="background:#6c63ff"></div>Static</div>
        <div class="lm-btn"        id="lm-pulse"   onclick="selLightMode('pulse')">  <div class="li" style="background:#39ff8a"></div>Pulse</div>
        <div class="lm-btn"        id="lm-rainbow" onclick="selLightMode('rainbow')"><div class="li" style="background:conic-gradient(red,yellow,green,cyan,blue,magenta,red);border-radius:50%"></div>Rainbow</div>
        <div class="lm-btn"        id="lm-wave"    onclick="selLightMode('wave')">   <div class="li" style="background:#33aaff"></div>Wave</div>
        <div class="lm-btn"        id="lm-ripple"  onclick="selLightMode('ripple')"> <div class="li" style="background:#ff44cc"></div>Ripple</div>
        <div class="lm-btn"        id="lm-off"     onclick="selLightMode('off')">    <div class="li" style="background:#222"></div>Off</div>
      </div>
      <div class="sec-lbl">Board Color</div>
      <div class="cp" id="boardCP"></div>
      <div class="spd-row">
        <label>Speed</label>
        <input type="range" min="1" max="10" value="5" id="lSpeed"
               oninput="document.getElementById('lSpeedV').textContent=this.value">
        <span class="spd-val" id="lSpeedV">5</span>
      </div>
      <div class="divider"></div>
      <div class="sec-lbl">Per-Key Overrides <span class="badge badge-green">Priority</span></div>
      <div id="overrideList">
        <div class="empty-state"><div class="empty-icon">&#x1F511;</div><div class="empty-text">No overrides yet</div></div>
      </div>
    </div>

    <!-- PROFILES -->
    <div class="sidebar-content" id="sp-profiles">
      <div class="sec-lbl">Profiles</div>
      <div id="profileListSidebar"></div>
      <button class="apply-btn" onclick="openNewProfileModal()" style="margin-top:4px">+ New Profile</button>
      <div class="divider"></div>
      <div class="sec-lbl">Import / Export</div>
      <div style="display:flex;gap:6px">
        <button class="clear-btn" style="margin:0;flex:1" onclick="exportProfiles()">Export JSON</button>
        <button class="clear-btn" style="margin:0;flex:1" onclick="importProfiles()">Import JSON</button>
      </div>
    </div>

    <!-- OBS -->
    <div class="sidebar-content" id="sp-obs">
      <div class="sec-lbl">OBS WebSocket</div>
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;padding:8px 10px;border-radius:8px;background:var(--surface2);border:1px solid var(--border)">
        <div id="obsStatusDot" style="width:9px;height:9px;border-radius:50%;background:#555;flex-shrink:0"></div>
        <span id="obsStatusLabel" style="font-size:11px;color:var(--text2)">Disconnected</span>
      </div>
      <div class="form-group">
        <label class="form-lbl">URL</label>
        <input class="form-input" id="obsUrl" type="text" value="ws://127.0.0.1:4455" />
      </div>
      <div class="form-group">
        <label class="form-lbl">Password</label>
        <input class="form-input" id="obsPassword" type="password" placeholder="Leave blank if none" />
      </div>
      <button class="apply-btn" onclick="obsConnectUI()">Connect to OBS</button>
      <button class="clear-btn" onclick="obsDisconnectUI()">Disconnect</button>
      <div class="divider"></div>
      <div style="font-size:11px;color:var(--text3);line-height:1.7">
        In OBS: <b>Tools &rarr; WebSocket Server Settings</b><br>
        Enable server, note the port, optionally set a password.<br>
        Enter matching URL + password above and click Connect.
      </div>
    </div>
  </div>

  <!-- MAIN -->
  <div class="main">
    <div class="topbar">
      <span class="topbar-title">Pad Layout</span>
      <span style="font-size:10px;color:var(--text3);margin:0 4px">|</span>
      <span style="font-size:11px;color:var(--text3)" id="selInfo">No pad selected</span>
      <div style="margin-left:auto;display:flex;align-items:center;gap:8px">
        <span style="font-size:10px;color:var(--text3)" id="saveStatus">Auto-save on</span>
        <span style="font-size:10px;color:var(--text3)">|</span>
        <div class="conn-dot" id="connDot" style="background:#ff4466"></div>
        <span style="font-size:10px;font-family:'JetBrains Mono',monospace;color:var(--text3)" id="connLabel">NOT CONNECTED</span>
      </div>
    </div>
    <div class="profile-bar" id="profileBar"></div>
    <div class="pad-area">
      <div class="launchpad" id="launchpad">
        <div class="lp-brand">NOVATION LAUNCHPAD MK2</div>
      </div>
    </div>
    <div class="statusbar">
      <span>&#x1F4E6; <span id="assignedCount">0</span> assigned</span>
      <span>&#x1F4A1; <span id="overrideCount">0</span> overrides</span>
      <span>&#x1F500; <span id="profCount">1</span> profiles</span>
      <span>&#x1F3B9; MIDI CH 1</span>
      <span style="margin-left:auto" id="lastAct">Ready</span>
    </div>
  </div>

  <!-- DETAIL PANEL -->
  <div class="detail-panel">
    <div class="detail-hdr">
      <div class="detail-kid" id="dKeyId">--</div>
      <div class="detail-kname" id="dKeyName">Select a pad</div>
      <button class="detail-close" onclick="closeDetail()">X</button>
    </div>
    <div class="detail-body">
      <div class="empty-state" id="dEmpty">
        <div class="empty-icon" style="font-size:26px;opacity:0.2">&#x1F3DB;</div>
        <div class="empty-text">Click any pad to configure it.<br><br>Press a pad on your hardware<br>to see it highlighted here.</div>
      </div>
      <div id="dForm" style="display:none">
        <div class="sec-lbl" style="margin-top:0">Pad Color <span class="badge badge-green">Per-Key Priority</span></div>
        <div class="kc-row" id="kcPicker"></div>
        <div class="divider"></div>
        <div class="ps-section">
          <div class="sec-lbl">Profile Switch</div>
          <select class="ps-select" id="psSwitchTarget"><option value="">-- None --</option></select>
        </div>
        <div class="form-group">
          <label class="form-lbl">Display Label</label>
          <input class="form-input" id="kLabel" type="text" placeholder="e.g. Mute Mic" />
        </div>
        <div class="form-group">
          <label class="form-lbl">Icon (emoji)</label>
          <input class="form-input" id="kIcon" type="text" placeholder="e.g. mic" maxlength="4" style="width:70px" />
        </div>
        <div class="divider"></div>
        <div class="form-group">
          <label class="form-lbl">Trigger Mode</label>
          <select class="form-input" id="kTriggerMode">
            <option value="press">Press</option>
            <option value="release">Release</option>
            <option value="hold">Hold (400ms)</option>
            <option value="toggle">Toggle</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-lbl">Action Type</label>
          <select class="form-input" id="kActType" onchange="updateKActType()">
            <option value="">-- None --</option>
            <option value="hotkey">Hotkey</option>
            <option value="media">Media Control</option>
            <option value="launch">Launch App</option>
            <option value="url">Open URL</option>
            <option value="text">Type Text</option>
            <option value="scene">OBS Scene</option>
            <option value="obs_mute">OBS Toggle Mute</option>
            <option value="obs_stream">OBS Toggle Stream</option>
            <option value="obs_record">OBS Toggle Record</option>
            <option value="focus_window">Focus Window</option>
            <option value="move_window">Move Window to Monitor</option>
            <option value="discord_mute">Discord Mute/Unmute</option>
            <option value="discord_deafen">Discord Deafen/Undeafen</option>
            <option value="powershell">Run PowerShell</option>
            <option value="delay">Delay (ms)</option>
          </select>
        </div>
        <div id="kActParam" class="form-group" style="display:none">
          <label class="form-lbl" id="kActParamLbl">Value</label>
          <input class="form-input" id="kActParamVal" type="text" placeholder="..." />
        </div>
        <div class="form-group" id="kMediaGroup" style="display:none">
          <label class="form-lbl">Media Command</label>
          <select class="form-input" id="kMediaCmd">
            <option>Play/Pause</option><option>Next Track</option><option>Prev Track</option>
            <option>Volume Up</option><option>Volume Down</option><option>Mute</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-lbl">Notes</label>
          <textarea class="form-input" id="kNotes" placeholder="Optional notes..."></textarea>
        </div>
        <button class="apply-btn" onclick="applyKeyConfig()">Apply Configuration</button>
        <button class="clear-btn"  onclick="clearKeyConfig()">Clear Pad</button>
      </div>
    </div>
  </div>
</div>

<!-- MODALS -->
<div class="modal-overlay" id="modalNewProfile">
  <div class="modal">
    <h3>New Profile</h3>
    <div class="form-group">
      <label class="form-lbl">Profile Name</label>
      <input class="form-input" id="newProfName" type="text" placeholder="e.g. Streaming, Gaming..."
             onkeydown="if(event.key==='Enter')createProfile()" />
    </div>
    <div class="form-group">
      <label class="form-lbl">Color</label>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px" id="newProfColorPicker"></div>
    </div>
    <div class="form-group">
      <label class="form-lbl">Start From</label>
      <select class="form-input" id="newProfFrom">
        <option value="blank">Blank</option>
        <option value="copy">Copy current profile</option>
      </select>
    </div>
    <div class="modal-btns">
      <button class="modal-btn modal-btn-cancel" onclick="closeModal('modalNewProfile')">Cancel</button>
      <button class="modal-btn modal-btn-ok"     onclick="createProfile()">Create</button>
    </div>
  </div>
</div>

<div class="modal-overlay" id="modalRename">
  <div class="modal">
    <h3>Rename Profile</h3>
    <div class="form-group">
      <label class="form-lbl">New Name</label>
      <input class="form-input" id="renameProfVal" type="text"
             onkeydown="if(event.key==='Enter')confirmRename()" />
    </div>
    <div class="modal-btns">
      <button class="modal-btn modal-btn-cancel" onclick="closeModal('modalRename')">Cancel</button>
      <button class="modal-btn modal-btn-ok"     onclick="confirmRename()">Rename</button>
    </div>
  </div>
</div>

<div class="modal-overlay" id="modalDelete">
  <div class="modal">
    <h3>Delete Profile</h3>
    <p>Delete "<strong id="deleteProfName"></strong>"? This cannot be undone.</p>
    <div class="modal-btns">
      <button class="modal-btn modal-btn-cancel"  onclick="closeModal('modalDelete')">Cancel</button>
      <button class="modal-btn modal-btn-danger"  onclick="confirmDelete()">Delete</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>
<script src="app.js"></script>
</body>
</html>
