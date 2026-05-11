@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@300;400;500;600&display=swap');
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0a0a0f;--surface:#12121a;--surface2:#1a1a26;--surface3:#22223a;
  --border:#2a2a42;--border2:#3a3a5a;
  --text:#e8e8f0;--text2:#9090b0;--text3:#5a5a7a;
  --accent:#6c63ff;--accent2:#8b83ff;
  --green:#39ff8a;--red:#ff4466;--orange:#ff9933;
}
html,body{height:100%;overflow:hidden}
body{background:var(--bg);color:var(--text);font-family:'Inter',sans-serif;font-size:13px;-webkit-font-smoothing:antialiased;user-select:none}
.app{display:flex;height:100vh;overflow:hidden}
.sidebar{width:260px;min-width:260px;background:var(--surface);border-right:1px solid var(--border);display:flex;flex-direction:column;overflow:hidden}
.sidebar-header{padding:12px 14px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:10px;flex-shrink:0}
.logo-dot{width:30px;height:30px;border-radius:7px;background:var(--accent);display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:#fff;flex-shrink:0}
.sidebar-title{font-size:13px;font-weight:600;color:var(--text)}
.sidebar-sub{font-size:9px;color:var(--text3);font-family:'JetBrains Mono',monospace;letter-spacing:1px}
.sidebar-tabs{display:flex;border-bottom:1px solid var(--border);flex-shrink:0}
.sidebar-tab{flex:1;padding:8px 2px;text-align:center;font-size:9px;font-weight:500;color:var(--text3);cursor:pointer;border-bottom:2px solid transparent;transition:all 0.2s;letter-spacing:0.4px;text-transform:uppercase}
.sidebar-tab:hover{color:var(--text2)}
.sidebar-tab.active{color:var(--accent2);border-bottom-color:var(--accent)}
.sidebar-content{flex:1;overflow-y:auto;padding:12px;display:none}
.sidebar-content.active{display:block}
.sidebar-content::-webkit-scrollbar{width:3px}
.sidebar-content::-webkit-scrollbar-thumb{background:var(--border2);border-radius:2px}
.sec-lbl{font-size:10px;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:var(--text3);margin:12px 0 7px;padding-left:1px}
.sec-lbl:first-child{margin-top:0}
.action-grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.act-btn{padding:8px 5px;border-radius:7px;border:1px solid var(--border);background:var(--surface2);color:var(--text2);cursor:pointer;text-align:center;font-size:10px;transition:all 0.15s;display:flex;flex-direction:column;align-items:center;gap:4px}
.act-btn:hover{border-color:var(--border2);color:var(--text)}
.act-btn.active{border-color:var(--accent);background:rgba(108,99,255,0.15);color:var(--accent2)}
.act-icon{font-size:15px;line-height:1}
.form-group{margin-bottom:9px}
.form-lbl{font-size:10px;font-weight:600;color:var(--text3);letter-spacing:0.5px;text-transform:uppercase;margin-bottom:4px;display:block}
.form-input{width:100%;padding:7px 9px;border-radius:6px;border:1px solid var(--border);background:var(--surface3);color:var(--text);font-size:12px;font-family:'Inter',sans-serif;outline:none;transition:border-color 0.15s;appearance:none;-webkit-appearance:none}
.form-input:focus{border-color:var(--accent)}
.form-input::placeholder{color:var(--text3)}
textarea.form-input{resize:vertical;min-height:52px}
select.form-input{cursor:pointer}
.divider{height:1px;background:var(--border);margin:10px 0}
.badge{display:inline-block;padding:2px 6px;border-radius:4px;font-size:9px;font-weight:600;letter-spacing:0.4px;text-transform:uppercase}
.badge-purple{background:rgba(108,99,255,0.2);color:var(--accent2)}
.badge-green{background:rgba(57,255,138,0.15);color:#39ff8a}
.badge-orange{background:rgba(255,153,51,0.15);color:#ff9933}
.lm-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px;margin-bottom:10px}
.lm-btn{padding:8px 4px;border-radius:7px;border:1px solid var(--border);background:var(--surface2);color:var(--text2);cursor:pointer;text-align:center;font-size:10px;font-weight:500;transition:all 0.15s;display:flex;flex-direction:column;align-items:center;gap:4px}
.lm-btn:hover{border-color:var(--border2)}
.lm-btn.active{border-color:var(--accent);background:rgba(108,99,255,0.15);color:var(--accent2)}
.li{width:18px;height:18px;border-radius:50%}
.cp{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:10px}
.csw{width:22px;height:22px;border-radius:4px;cursor:pointer;border:2px solid transparent;transition:all 0.12s;flex-shrink:0}
.csw:hover{transform:scale(1.2)}
.csw.active{border-color:#fff;transform:scale(1.05)}
.spd-row{display:flex;align-items:center;gap:8px;margin-bottom:8px}
.spd-row label{font-size:11px;color:var(--text2);min-width:56px}
.spd-row input[type=range]{flex:1;accent-color:var(--accent);cursor:pointer}
.spd-val{font-size:10px;color:var(--text3);min-width:28px;text-align:right;font-family:'JetBrains Mono',monospace}
.prof-row{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:8px;border:1px solid var(--border);background:var(--surface2);margin-bottom:6px;transition:border-color 0.2s}
.prof-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.prof-name{flex:1;font-size:12px;color:var(--text2)}
.prof-name.active-name{color:var(--text);font-weight:600}
.prof-action-btn{font-size:11px;color:var(--text3);cursor:pointer;padding:3px 6px;border-radius:4px;border:1px solid var(--border);background:transparent;transition:all 0.15s;font-family:'Inter',sans-serif}
.prof-action-btn:hover{border-color:var(--border2);color:var(--text2)}
.main{flex:1;display:flex;flex-direction:column;overflow:hidden;min-width:0}
.topbar{padding:10px 16px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:10px;background:var(--surface);flex-shrink:0}
.topbar-title{font-size:12px;font-weight:600;color:var(--text2)}
.conn-dot{width:8px;height:8px;border-radius:50%;transition:background 0.3s}
.profile-bar{background:var(--surface);border-bottom:1px solid var(--border);padding:7px 14px;display:flex;align-items:center;gap:7px;overflow-x:auto;flex-shrink:0;min-height:42px}
.profile-bar::-webkit-scrollbar{height:3px}
.profile-bar::-webkit-scrollbar-thumb{background:var(--border2);border-radius:2px}
.profile-chip{display:flex;align-items:center;gap:5px;padding:4px 10px;border-radius:7px;border:1px solid var(--border);background:var(--surface2);cursor:pointer;font-size:11px;color:var(--text2);transition:all 0.15s;white-space:nowrap;flex-shrink:0}
.profile-chip:hover{border-color:var(--border2);color:var(--text)}
.profile-chip.active{border-color:var(--accent);background:rgba(108,99,255,0.15);color:var(--accent2)}
.pdot{width:8px;height:8px;border-radius:50%;flex-shrink:0}
.pdel{margin-left:5px;font-size:11px;color:var(--text3);padding:0 2px;border-radius:3px;line-height:1;transition:color 0.1s}
.pdel:hover{color:var(--red) !important}
.profile-add{padding:4px 10px;border-radius:7px;border:1px dashed var(--border2);background:transparent;cursor:pointer;font-size:11px;color:var(--text3);transition:all 0.15s;white-space:nowrap;flex-shrink:0;font-family:'Inter',sans-serif}
.profile-add:hover{border-color:var(--accent);color:var(--accent2)}
.pad-area{flex:1;display:flex;align-items:center;justify-content:center;padding:14px;overflow:auto;background:var(--bg)}
.launchpad{background:#131320;border:2px solid #262640;border-radius:18px;padding:20px 16px 20px 20px;flex-shrink:0}
.lp-brand{font-size:8px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:var(--text3);margin-bottom:12px;font-family:'JetBrains Mono',monospace}
.lp-top{display:flex;gap:5px;margin-bottom:7px;padding-left:28px}
.lp-grid-area{display:flex;gap:5px}
.lp-grid{display:flex;flex-direction:column;gap:4px}
.lp-row{display:flex;gap:4px;align-items:center}
.row-lbl{width:24px;font-size:8px;color:var(--text3);text-align:center;font-family:'JetBrains Mono',monospace;flex-shrink:0}
.lp-right{display:flex;flex-direction:column;gap:4px;margin-left:5px}
.pad{width:52px;height:52px;border-radius:7px;border:1px solid rgba(255,255,255,0.07);background:#181828;cursor:pointer;position:relative;transition:transform 0.1s,border-color 0.15s;display:flex;align-items:center;justify-content:center;overflow:hidden;flex-shrink:0}
.pad:hover{border-color:rgba(255,255,255,0.25);transform:scale(1.06)}
.pad:active{transform:scale(0.95)}
.pad.sel{border:2px solid var(--accent) !important;box-shadow:0 0 0 2px rgba(108,99,255,0.3)}
.pad.ps-pad{border:1px solid rgba(255,153,51,0.45) !important}
.pad.ps-pad.sel{border:2px solid var(--orange) !important;box-shadow:0 0 0 2px rgba(255,153,51,0.25)}
.pad.hw-press{border-color:rgba(255,255,255,0.9) !important;transform:scale(0.92) !important;filter:brightness(1.4)}
.btn-round{width:40px;height:40px;border-radius:50%;border:1px solid rgba(255,255,255,0.09);background:#151528;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all 0.1s;position:relative;flex-shrink:0}
.btn-round:hover{border-color:rgba(255,255,255,0.28);transform:scale(1.07)}
.btn-round:active{transform:scale(0.94)}
.btn-round.sel{border:2px solid var(--accent) !important;box-shadow:0 0 0 2px rgba(108,99,255,0.3)}
.btn-round.ps-pad{border:1px solid rgba(255,153,51,0.45) !important}
.btn-round.hw-press{border-color:rgba(255,255,255,0.9) !important;transform:scale(0.88) !important;filter:brightness(1.4)}
.pad-lbl{font-size:7px;font-weight:600;color:rgba(255,255,255,0.3);position:absolute;bottom:2px;left:0;right:0;text-align:center;font-family:'JetBrains Mono',monospace;pointer-events:none;line-height:1}
.pad-icon{font-size:16px;pointer-events:none;line-height:1}
.pad-name{font-size:7px;color:rgba(255,255,255,0.75);text-align:center;padding:2px;line-height:1.2;pointer-events:none;word-break:break-word;max-width:100%}
.btn-round-lbl{font-size:6px;color:rgba(255,255,255,0.3);text-align:center;line-height:1.2;font-family:'JetBrains Mono',monospace;pointer-events:none}
.ps-overlay{position:absolute;top:2px;right:2px;width:8px;height:8px;border-radius:50%;pointer-events:none;z-index:2}
.detail-panel{width:275px;min-width:275px;background:var(--surface);border-left:1px solid var(--border);display:flex;flex-direction:column;overflow:hidden}
.detail-hdr{padding:11px 13px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:7px;flex-shrink:0}
.detail-kid{background:var(--surface3);border:1px solid var(--border2);border-radius:5px;padding:3px 8px;font-size:10px;font-weight:600;font-family:'JetBrains Mono',monospace;color:var(--accent2);white-space:nowrap}
.detail-kname{font-size:11px;color:var(--text2);flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.detail-close{width:22px;height:22px;min-width:22px;border-radius:4px;border:1px solid var(--border);background:transparent;color:var(--text3);cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:13px;transition:all 0.15s;font-family:'Inter',sans-serif;padding:0}
.detail-close:hover{border-color:var(--red);color:var(--red)}
.detail-body{flex:1;overflow-y:auto;padding:12px}
.detail-body::-webkit-scrollbar{width:3px}
.detail-body::-webkit-scrollbar-thumb{background:var(--border2);border-radius:2px}
.kc-row{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:10px}
.kcs{width:21px;height:21px;border-radius:4px;cursor:pointer;border:2px solid transparent;transition:all 0.12s;flex-shrink:0}
.kcs:hover{transform:scale(1.22)}
.kcs.active{border-color:#fff;transform:scale(1.1)}
.kc-none{width:21px;height:21px;border-radius:4px;cursor:pointer;border:1px dashed var(--border2);background:var(--surface2);display:flex;align-items:center;justify-content:center;font-size:10px;color:var(--text3);transition:all 0.12s;flex-shrink:0}
.kc-none:hover{border-color:var(--text2);color:var(--text2)}
.kc-none.active{border-color:var(--accent2);color:var(--accent2)}
.ps-section{background:rgba(255,153,51,0.06);border:1px solid rgba(255,153,51,0.18);border-radius:8px;padding:10px;margin-bottom:10px}
.ps-section .sec-lbl{color:#ff9933;margin-top:0}
.ps-select{width:100%;padding:7px 9px;border-radius:6px;border:1px solid rgba(255,153,51,0.25);background:var(--surface3);color:var(--text);font-size:12px;font-family:'Inter',sans-serif;outline:none;cursor:pointer;appearance:none;-webkit-appearance:none}
.ps-select:focus{border-color:var(--orange)}
.apply-btn{width:100%;padding:8px;border-radius:7px;background:var(--accent);border:none;color:#fff;font-size:12px;font-weight:600;cursor:pointer;transition:all 0.15s;margin-top:6px;font-family:'Inter',sans-serif}
.apply-btn:hover{background:var(--accent2);transform:translateY(-1px)}
.apply-btn:active{transform:translateY(0)}
.clear-btn{width:100%;padding:7px;border-radius:7px;background:transparent;border:1px solid var(--border2);color:var(--text3);font-size:11px;cursor:pointer;transition:all 0.15s;margin-top:5px;font-family:'Inter',sans-serif}
.clear-btn:hover{border-color:var(--red);color:var(--red)}
.statusbar{padding:5px 16px;border-top:1px solid var(--border);display:flex;align-items:center;gap:14px;background:var(--surface);font-size:9px;color:var(--text3);font-family:'JetBrains Mono',monospace;flex-shrink:0;flex-wrap:wrap}
.statusbar span{display:flex;align-items:center;gap:3px}
.empty-state{display:flex;flex-direction:column;align-items:center;justify-content:center;height:130px;gap:8px}
.empty-icon{font-size:26px;opacity:0.2}
.empty-text{font-size:11px;color:var(--text3);text-align:center;line-height:1.6}
.modal-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.75);z-index:5000;align-items:center;justify-content:center}
.modal-overlay.open{display:flex}
.modal{background:var(--surface);border:1px solid var(--border2);border-radius:14px;padding:22px;width:340px;max-width:90vw}
.modal h3{font-size:14px;font-weight:600;margin-bottom:14px;color:var(--text)}
.modal p{font-size:12px;color:var(--text2);margin-bottom:8px;line-height:1.5}
.modal-btns{display:flex;gap:8px;justify-content:flex-end;margin-top:16px}
.modal-btn{padding:7px 16px;border-radius:7px;font-size:11px;font-weight:600;cursor:pointer;font-family:'Inter',sans-serif;transition:all 0.15s}
.modal-btn-cancel{background:transparent;border:1px solid var(--border2);color:var(--text2)}
.modal-btn-cancel:hover{border-color:var(--text2)}
.modal-btn-ok{background:var(--accent);border:none;color:#fff}
.modal-btn-ok:hover{background:var(--accent2)}
.modal-btn-danger{background:var(--red);border:none;color:#fff}
.modal-btn-danger:hover{opacity:0.85}
.toast{position:fixed;bottom:20px;left:50%;transform:translateX(-50%) translateY(12px);background:var(--surface3);border:1px solid var(--border2);border-radius:9px;padding:9px 18px;font-size:12px;color:var(--text);opacity:0;transition:all 0.25s;pointer-events:none;z-index:9999;white-space:nowrap}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.toast.toast-success{border-color:rgba(57,255,138,0.4);color:#39ff8a}
.toast.toast-error{border-color:rgba(255,68,102,0.4);color:#ff4466}
::-webkit-scrollbar{width:4px;height:4px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:2px}
