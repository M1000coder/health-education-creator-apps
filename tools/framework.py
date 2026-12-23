#!/usr/bin/env python3
"""Wave 5 generator framework. Original code, MIT, no dependencies."""
import html, json, os

ROOT = os.path.join(os.path.dirname(__file__), "..")
APPS_DIR = os.path.join(ROOT, "apps")

THEMES = [
 ("#eef6f3","#ffffff","#14332a","#557066","#0b7a5c","#ffffff","#cfe3da"),
 ("#101820","#1a2632","#edf4f8","#a3b8c6","#38bdf8","#06202f","#2a3c4c"),
 ("#fdf6ec","#fffdf8","#3a2a12","#7c6a4d","#b45309","#ffffff","#ecdcc0"),
 ("#f3efff","#ffffff","#2a1d5c","#665a99","#6d28d9","#ffffff","#ddd2fb"),
 ("#fff0f0","#ffffff","#451a1a","#8a5c5c","#c62828","#ffffff","#f3d3d3"),
 ("#0f1f1a","#18302a","#e6f4ee","#9dbfb2","#34d399","#06231a","#27493f"),
 ("#eef1fb","#ffffff","#1c2340","#5b648a","#3b4fd8","#ffffff","#d5dbf2"),
 ("#faf7f0","#ffffff","#2e2418","#77664e","#8a5a12","#ffffff","#e7dcc6"),
 ("#ecfeff","#ffffff","#083344","#4d7282","#0e7490","#ffffff","#c3e8ef"),
 ("#171321","#241c38","#f1ecff","#b3a8d6","#a78bfa","#1c1033","#3a2f5c"),
 ("#f7fee7","#ffffff","#26330c","#66744a","#4d7c0f","#ffffff","#e0ecc2"),
 ("#fdf0f3","#ffffff","#3d1d2b","#7d5a6a","#be185d","#ffffff","#f3d3de"),
 ("#111827","#1f2937","#f9fafb","#aab4c2","#f59e0b","#241a02","#374151"),
 ("#e8f4f8","#ffffff","#10333f","#52707c","#0277bd","#ffffff","#c8e2ec"),
 ("#fff8e6","#fffdf5","#3a2c07","#7a6a3d","#a16207","#ffffff","#efe0b8"),
 ("#f0fdf4","#ffffff","#14532d","#5b7d68","#15803d","#ffffff","#cdeed6"),
 ("#1c1917","#292524","#fafaf9","#b8aea6","#fb923c","#2a1202","#44403c"),
 ("#fdf4ff","#ffffff","#3b103f","#7c5a80","#a21caf","#ffffff","#eed3f2"),
 ("#eff6ff","#ffffff","#172554","#5b6b9c","#1d4ed8","#ffffff","#d3e0fa"),
 ("#fff7ed","#ffffff","#431407","#8a5a44","#c2410c","#ffffff","#fed7aa"),
]
FONTS = [
 "system-ui,-apple-system,'Segoe UI',sans-serif",
 "Georgia,'Times New Roman',serif",
 "'Trebuchet MS',system-ui,sans-serif",
 "Verdana,system-ui,sans-serif",
 "'Palatino Linotype',Palatino,Georgia,serif",
 "ui-monospace,'SF Mono',Menlo,Consolas,monospace",
 "Charter,Georgia,serif",
 "'Avenir Next',system-ui,sans-serif",
]

CSS = """
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);line-height:1.55}
a{color:var(--accent)}button,input,select,textarea{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:4px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--surface);padding:8px 14px;z-index:9}
.shell{max-width:1120px;margin:0 auto;padding:20px 16px 48px}
header.top{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;padding:16px 0 14px;border-bottom:2px solid var(--line)}
.brand{display:flex;gap:14px;align-items:center;min-width:0}
.mark{width:52px;height:52px;flex:0 0 52px;background:var(--accent);color:var(--on);display:grid;place-items:center;font-weight:800;font-size:20px;border-radius:var(--radius)}
.mark.circle{border-radius:50%}.mark.square{border-radius:4px}
.mark.diamond{transform:rotate(45deg);border-radius:10px}.mark.diamond span{transform:rotate(-45deg)}
h1{font-size:clamp(26px,4.5vw,38px);line-height:1.05;margin:0;letter-spacing:-.02em}
.tag{color:var(--muted);margin:4px 0 0;max-width:58ch}
.cat{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.toolbar{display:flex;flex-wrap:wrap;gap:8px}
.btn{background:var(--accent);color:var(--on);border:2px solid var(--accent);border-radius:var(--radius);padding:9px 15px;font-weight:700;cursor:pointer;min-height:44px}
.btn:hover{filter:brightness(1.08)}.btn.ghost{background:transparent;color:var(--ink);border-color:var(--line)}
.btn.small{padding:6px 11px;min-height:38px;font-size:14px}
main{padding-top:20px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}.grid-side{display:grid;grid-template-columns:360px 1fr;gap:16px;align-items:start}
@media(max-width:820px){.grid2,.grid-side{grid-template-columns:1fr}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.card h2{margin:0 0 10px;font-size:19px}.card h3{margin:16px 0 8px;font-size:16px}
label{display:block;font-weight:650;font-size:14px;margin:12px 0 5px}
input[type=text],input[type=number],input[type=time],input[type=color],select,textarea{width:100%;background:var(--bg);border:1px solid var(--line);border-radius:calc(var(--radius)*.7);padding:10px 12px;min-height:44px}
input[type=range]{width:100%;min-height:44px}
textarea{min-height:96px;resize:vertical}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.row>*{flex:1}.row>.btn{flex:0 0 auto}
.stat{font-size:30px;font-weight:800;line-height:1.1}.muted{color:var(--muted)}.small{font-size:13px}
.pill{display:inline-block;padding:2px 10px;border:1px solid var(--line);border-radius:999px;font-size:12px;font-weight:700;margin:2px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
ul.clean{list-style:none;padding:0;margin:0}ul.clean li{padding:9px 0;border-bottom:1px solid var(--line)}
.bar{height:12px;background:var(--bg);border:1px solid var(--line);border-radius:999px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--accent)}
canvas.stage{width:100%;height:auto;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)}
pre.out{background:var(--bg);border:1px solid var(--line);border-radius:calc(var(--radius)*.7);padding:12px;overflow:auto;white-space:pre-wrap;word-break:break-word;font-size:13px}
footer{margin-top:28px;color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:14px}
.toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%) translateY(80px);background:var(--ink);color:var(--bg);padding:11px 18px;border-radius:999px;font-weight:700;transition:transform .25s;z-index:20;max-width:92vw;text-align:center}
.toast.show{transform:translateX(-50%)}
.bigbtn{min-height:64px;font-size:19px;width:100%}
@media print{.toolbar,.no-print{display:none!important}body{background:#fff}.card{box-shadow:none;break-inside:avoid}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

HELPERS = r"""
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const fmt=(n,d=2)=>Number(n||0).toLocaleString(undefined,{maximumFractionDigits:d});
const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
const lines=s=>String(s||"").split(/\n+/).map(x=>x.trim()).filter(Boolean);
const nums=s=>String(s||"").split(/[\s,;]+/).map(Number).filter(x=>Number.isFinite(x));
let S,_loaded=false; try{const _raw=localStorage.getItem(KEY);S=_raw?JSON.parse(_raw):Core.sample();_loaded=!!_raw}catch(e){S=Core.sample()}
if(!S||typeof S!=="object"||!Array.isArray(S.entries))S=Core.sample();
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){toast("Storage full — export your data")}}
function toast(m){const t=$("#toast");t.textContent=m;t.classList.add("show");clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove("show"),2800)}
function download(name,text,type="application/json"){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),900)}
function values(){const v={};$$("[data-field]").forEach(el=>{v[el.dataset.field]=el.type==="number"||el.type==="range"?Number(el.value):el.value});return v}
function setValues(v){$$("[data-field]").forEach(el=>{if(v&&v[el.dataset.field]!==undefined)el.value=v[el.dataset.field]})}
function renderEntries(){
 const box=$("#entries");if(!box)return;
 box.innerHTML=S.entries.length?S.entries.map(e=>`<li><strong>${esc(e.summary)}</strong><br><span class="muted small">${esc(e.date)}</span> <button class="btn ghost small" data-del="${e.id}" aria-label="Delete entry">Delete</button> <button class="btn ghost small" data-load="${e.id}">Reload</button></li>`).join(""):'<li class="muted">No saved snapshots yet — press “Save snapshot”.</li>';
 const c=$("#entry-count");if(c)c.textContent=S.entries.length;
}
function render(){let r;try{r=Core.compute(values())}catch(e){r={error:String(e.message||e)}}
 const out=$("#result");if(out)out.innerHTML=r&&r.error?`<p role="alert">⚠️ ${esc(r.error)}</p>`:resultHTML(r);
 window._lastResult=r;renderEntries();if(typeof extraRender==="function")extraRender(r);}
document.addEventListener("input",e=>{if(e.target.matches("[data-field]"))render()});
document.addEventListener("click",e=>{
 const d=e.target.closest("[data-del]"),l=e.target.closest("[data-load]");
 if(d){S.entries=S.entries.filter(x=>x.id!==d.dataset.del);save();render();toast("Deleted")}
 if(l){const en=S.entries.find(x=>x.id===l.dataset.load);if(en){setValues(en.values);render();toast("Snapshot reloaded")}}
});
$("#btn-save").onclick=()=>{const v=values();let r;try{r=Core.compute(v)}catch(e){toast("Fix the inputs first");return}
 S.entries.unshift({id:uid(),date:new Date().toLocaleString(),values:v,summary:r.summary||"Snapshot"});save();render();toast("Saved locally ✓")};
$("#btn-export").onclick=()=>download(KEY+".json",JSON.stringify(S,null,2));
$("#btn-csv").onclick=()=>{const rows=[["date","summary"],...S.entries.map(e=>[e.date,e.summary])];
 download(KEY+".csv",rows.map(r=>r.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(",")).join("\n"),"text/csv")};
$("#btn-import").onclick=()=>$("#file-import").click();
$("#file-import").onchange=e=>{const f=e.target.files[0];if(!f)return;f.text().then(t=>{try{const d=JSON.parse(t);if(!d||!Array.isArray(d.entries))throw 0;S=d;save();render();toast("Imported ✓")}catch(_){toast("Invalid JSON file")}}) };
$("#btn-reset").onclick=()=>{if(confirm("Reset this app to its sample data?")){S=Core.sample();save();setValues(S.values||{});render();toast("Reset done")}};
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();save();toast("Saved locally ✓")}});
if(_loaded)setValues(S.values||{});render();
"""

def field_html(f):
    fid, label, typ, default = f[0], f[1], f[2], f[3]
    opts = f[4] if len(f) > 4 else None
    if typ == "select":
        options = "".join(
            f'<option value="{html.escape(str(o))}"{" selected" if str(o)==str(default) else ""}>{html.escape(str(o))}</option>'
            for o in opts)
        return f'<label for="f-{fid}">{html.escape(label)}</label><select id="f-{fid}" data-field="{fid}">{options}</select>'
    if typ == "textarea":
        return (f'<label for="f-{fid}">{html.escape(label)}</label>'
                f'<textarea id="f-{fid}" data-field="{fid}">{html.escape(str(default))}</textarea>')
    step = ' step="any"' if typ in ("number", "range") else ""
    extra = ""
    if opts and typ == "range":
        extra = f' min="{opts[0]}" max="{opts[1]}" step="{opts[2] if len(opts)>2 else 1}"'
    return (f'<label for="f-{fid}">{html.escape(label)}</label>'
            f'<input id="f-{fid}" data-field="{fid}" type="{typ}" value="{html.escape(str(default), quote=True)}"{step}{extra}>')

def render_app(app, idx):
    bg, surface, ink, muted, accent, on, line = THEMES[idx % len(THEMES)]
    font = FONTS[idx % len(FONTS)]
    radius = [18, 6, 26, 10, 14, 4][idx % 6]
    mark_cls = ["", "circle", "square", "diamond"][idx % 4]
    initials = "".join(w[0] for w in app["name"].split()[:2]).upper()
    feats = "".join(f"<li>{html.escape(f)}</li>" for f in app["features"])
    fields = "\n".join(field_html(f) for f in app["fields"])
    layout = ["grid-side", "grid2"][idx % 2]
    disclaimer = app.get("disclaimer", "")
    disc_html = f'<p class="small muted" role="note">{html.escape(disclaimer)}</p>' if disclaimer else ""
    api_html = f'<p class="small muted">{html.escape(app["api_note"])}</p>' if app.get("api_note") else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{html.escape(app['tagline'])}">
<title>{html.escape(app['name'])} — free, offline, local-first</title>
<style>:root{{--bg:{bg};--surface:{surface};--ink:{ink};--muted:{muted};--accent:{accent};--on:{on};--line:{line};--font:{font};--radius:{radius}px}}{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div class="shell">
<header class="top">
 <div class="brand"><div class="mark {mark_cls}" aria-hidden="true"><span>{initials}</span></div>
 <div><div class="cat">{html.escape(app['cat'])}</div><h1>{html.escape(app['name'])}</h1>
 <p class="tag">{html.escape(app['tagline'])}</p></div></div>
 <nav class="toolbar" aria-label="Data tools">
  <button class="btn ghost small" id="btn-export">Export JSON</button>
  <button class="btn ghost small" id="btn-csv">Export CSV</button>
  <button class="btn ghost small" id="btn-import">Import</button>
  <input type="file" id="file-import" accept=".json,application/json" hidden aria-label="Import JSON file">
  <button class="btn ghost small" id="btn-reset">Reset</button>
  <a class="btn ghost small" href="../index.html" style="text-decoration:none;display:inline-grid;place-items:center">All apps</a>
 </nav>
</header>
<main id="main">
<div class="{layout}">
 <section class="card" aria-labelledby="h-inputs"><h2 id="h-inputs">Your inputs</h2>
 {fields}
 <p style="margin-top:16px"><button class="btn" id="btn-save">Save snapshot</button></p>
 {disc_html}{api_html}
 </section>
 <section class="card" aria-labelledby="h-result"><h2 id="h-result">Result</h2>
 <div id="result" aria-live="polite"></div>
 {app.get('extra_html','')}
 </section>
</div>
<div class="grid" style="margin-top:16px">
 <section class="card"><h2>Saved snapshots (<span id="entry-count">0</span>)</h2>
 <ul class="clean" id="entries"></ul>
 <p class="muted small">Stored only in this browser (localStorage). Export JSON to back up or move your data.</p></section>
 <section class="card"><h2>What it does</h2><ul>{feats}</ul>
 <p class="muted small">Free and open source (MIT). Works fully offline from this single file — no account, no tracking, no uploads.</p></section>
</div>
</main>
<footer>Part of Wave 5 — Health · Education · Creator · Productivity · Accessibility. Single-file app, MIT licence.</footer>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>
"use strict";
const KEY="{app['key']}";
const Core=(()=>{{
{app['core']}
}})();
function resultHTML(r){{
{app['result']}
}}
{app.get('extra_js','')}
{HELPERS}
</script>
</body>
</html>
"""
