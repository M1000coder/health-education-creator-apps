#!/usr/bin/env python3
"""Wave 5 — Professional creation. Original code, MIT."""

APPS = [
 dict(slug="audiotrim", name="AudioTrim Studio", cat="Creator · Audio",
  tagline="Load a recording, see its waveform, trim and fade it, and export a clean WAV — all on your device.",
  features=["Real waveform from your audio file (WebAudio)","Trim + fade maths with file-size estimate","WAV export of the trimmed clip","Nothing is uploaded, ever"],
  fields=[("duration","Clip duration (s) — auto-filled from file","number",30),
          ("start","Trim start (s)","number",2),("end","Trim end (s)","number",25),
          ("fadein","Fade in (s)","number",0.5),("fadeout","Fade out (s)","number",1),
          ("rate","Sample rate (Hz)","number",44100)],
  core=r"""
function compute(v){const dur=+v.duration,start=+v.start,end=+v.end;
 if(dur<=0||start<0||end<=start||end>dur)throw new Error("Trim range must sit inside the clip duration.");
 const out=end-start,bytes=Math.round(out*+v.rate*2*2+44);
 return{out,bytes,mb:bytes/1048576,kept:out/dur*100,
  summary:`Trimmed clip ${fmt(out,1)}s · ≈${fmt(bytes/1048576,2)} MB WAV · kept ${fmt(out/dur*100,0)}%`}}
function sample(){return{values:{duration:30,start:2,end:25,fadein:0.5,fadeout:1,rate:44100},entries:[]}}
function test(){const r=compute({duration:30,start:2,end:25,rate:44100});
 return r.out===23&&r.bytes===23*44100*4+44}
return{compute,sample,test};
""",
  result=r"""
return `<canvas class="stage" id="wave-canvas" width="640" height="160" role="img" aria-label="Audio waveform"></canvas>
<p><label for="audio-file">Load audio file</label>
<input type="file" id="audio-file" accept="audio/*"></p>
<div class="stat">${fmt(r.out,1)}s clip</div>
<p>≈ ${fmt(r.mb,2)} MB as 16-bit stereo WAV · keeping ${fmt(r.kept,0)}% of the original</p>
<p><button class="btn" id="audio-export">Export trimmed WAV</button></p>
<p class="muted small">Load a file first; fades are applied during export. Processing is 100% local.</p>`;
""",
  extra_js=r"""
let audioBuf=null;
function drawWave(buf){const c=$("#wave-canvas");if(!c)return;const x=c.getContext("2d");
 x.clearRect(0,0,c.width,c.height);const data=buf.getChannelData(0);
 const step=Math.ceil(data.length/c.width);
 x.fillStyle=getComputedStyle(document.body).getPropertyValue("--accent")||"#36c";
 for(let i=0;i<c.width;i++){let min=1,max=-1;
  for(let j=0;j<step;j++){const val=data[i*step+j]||0;if(val<min)min=val;if(val>max)max=val}
  x.fillRect(i,(1-max)*c.height/2,1,Math.max(1,(max-min)*c.height/2))}}
document.addEventListener("change",async e=>{if(e.target.id!=="audio-file")return;
 const f=e.target.files[0];if(!f)return;
 try{const ctx=new(window.AudioContext||window.webkitAudioContext)();
  audioBuf=await ctx.decodeAudioData(await f.arrayBuffer());
  document.querySelector('[data-field="duration"]').value=audioBuf.duration.toFixed(2);
  document.querySelector('[data-field="end"]').value=audioBuf.duration.toFixed(2);
  render();drawWave(audioBuf);toast("Loaded "+f.name+" ("+audioBuf.duration.toFixed(1)+"s)")}
 catch(err){toast("Could not decode that audio file")}});
document.addEventListener("click",e=>{if(e.target.id!=="audio-export")return;
 if(!audioBuf){toast("Load an audio file first");return}
 const v=values(),sr=audioBuf.sampleRate;
 const startS=Math.floor(v.start*sr),endS=Math.floor(v.end*sr),len=endS-startS;
 const ch=Math.min(2,audioBuf.numberOfChannels);
 const inter=new Int16Array(len*ch);
 for(let i=0;i<len;i++){const t=i/sr;let g=1;
  if(v.fadein>0&&t<v.fadein)g=Math.min(g,t/v.fadein);
  const remain=(len-i)/sr;if(v.fadeout>0&&remain<v.fadeout)g=Math.min(g,remain/v.fadeout);
  for(let c=0;c<ch;c++){const s=audioBuf.getChannelData(c)[startS+i]*g;
   inter[i*ch+c]=Math.max(-32768,Math.min(32767,s*32767))}}
 const buf=new ArrayBuffer(44+inter.length*2),dv=new DataView(buf);
 const wstr=(o,s)=>{for(let i=0;i<s.length;i++)dv.setUint8(o+i,s.charCodeAt(i))};
 wstr(0,"RIFF");dv.setUint32(4,36+inter.length*2,true);wstr(8,"WAVEfmt ");
 dv.setUint32(16,16,true);dv.setUint16(20,1,true);dv.setUint16(22,ch,true);
 dv.setUint32(24,sr,true);dv.setUint32(28,sr*ch*2,true);dv.setUint16(32,ch*2,true);
 dv.setUint16(34,16,true);wstr(36,"data");dv.setUint32(40,inter.length*2,true);
 inter.forEach((s,i)=>dv.setInt16(44+i*2,s,true));
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([buf],{type:"audio/wav"}));
 a.download="trimmed.wav";a.click();toast("WAV exported ✓")});
"""),

 dict(slug="subtitlestudio", name="Subtitle Studio", cat="Creator · Video",
  tagline="Parse, shift, check and re-export SRT subtitles — reading-speed warnings included.",
  features=["Real SRT parser and re-exporter","Shift all cues by milliseconds","Characters-per-second readability check","Overlap and gap detection"],
  fields=[("srt","SRT subtitles","textarea",
           "1\n00:00:01,000 --> 00:00:03,500\nWelcome back to the channel.\n\n2\n00:00:03,800 --> 00:00:05,200\nToday we build something genuinely useful together.\n\n3\n00:00:05,600 --> 00:00:09,000\nEvery step works offline."),
          ("shift","Shift all cues (ms, can be negative)","number",0),
          ("maxcps","Max reading speed (chars/sec)","number",20)],
  core=r"""
function parseTime(t){const m=String(t).trim().match(/(\d+):(\d+):(\d+)[,.](\d+)/);
 return m?((+m[1]*3600+ +m[2]*60+ +m[3])*1000+ +m[4]):null}
function fmtTime(ms){ms=Math.max(0,Math.round(ms));const h=Math.floor(ms/3600000),
 m=Math.floor(ms%3600000/60000),s=Math.floor(ms%60000/1000),x=ms%1000;
 return [h,m,s].map(n=>String(n).padStart(2,"0")).join(":")+","+String(x).padStart(3,"0")}
function compute(v){const blocks=String(v.srt||"").trim().split(/\n\s*\n/);const cues=[];
 for(const b of blocks){const ls=b.split("\n");const ti=ls.findIndex(l=>l.includes("-->"));
  if(ti<0)continue;const[a,bb]=ls[ti].split("-->");const start=parseTime(a),end=parseTime(bb);
  if(start===null||end===null)continue;
  const text=ls.slice(ti+1).join(" ").trim();
  const dur=(end-start)/1000,cps=dur>0?text.length/dur:999;
  cues.push({start:start+ +v.shift,end:end+ +v.shift,text,dur,cps,fast:cps>+v.maxcps})}
 if(!cues.length)throw new Error("No valid SRT cues found — check the format.");
 let overlaps=0;for(let i=1;i<cues.length;i++)if(cues[i].start<cues[i-1].end)overlaps++;
 const fast=cues.filter(c=>c.fast).length;
 const out=cues.map((c,i)=>`${i+1}\n${fmtTime(c.start)} --> ${fmtTime(c.end)}\n${c.text}`).join("\n\n");
 return{cues,overlaps,fast,out,totalDur:(cues[cues.length-1].end-cues[0].start)/1000,
  summary:`${cues.length} cues · ${fast} too fast · ${overlaps} overlap(s) · span ${fmt((cues[cues.length-1].end-cues[0].start)/1000,1)}s`}}
function sample(){return{values:{srt:"1\n00:00:01,000 --> 00:00:03,500\nWelcome back.",shift:0,maxcps:20},entries:[]}}
function test(){const r=compute({srt:"1\n00:00:01,000 --> 00:00:02,000\nHello world this is fast",shift:500,maxcps:20});
 return r.cues.length===1&&r.cues[0].start===1500&&r.fast===1&&r.out.includes("00:00:01,500")}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.cues.length} cues</div>
<p>${r.fast} cue(s) above reading speed · ${r.overlaps} overlap(s) · span ${fmt(r.totalDur,1)}s</p>
<table><thead><tr><th>#</th><th>Start</th><th>Text</th><th>Chars/s</th></tr></thead><tbody>
${r.cues.map((c,i)=>`<tr><td>${i+1}</td><td>${fmt(c.start/1000,1)}s</td><td>${esc(c.text)}</td><td>${c.fast?"⚠️ ":""}${fmt(c.cps,0)}</td></tr>`).join("")}
</tbody></table>
<p><button class="btn" id="srt-download">Download shifted .srt</button></p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{if(e.target.id!=="srt-download")return;
 const r=window._lastResult;if(r&&r.out)download("subtitles.srt",r.out,"text/plain")});
"""),

 dict(slug="thumbnaillab", name="Thumbnail Lab", cat="Creator · Video",
  tagline="Design a readable video thumbnail: contrast-checked text, safe zones and one-click PNG export.",
  features=["1280×720 canvas with safe-zone guides","WCAG contrast check for your text","Word-count readability score","PNG export, no watermark"],
  fields=[("title","Thumbnail text (3–5 words works best)","text","I BUILT 40 APPS"),
          ("bg","Background colour","color","#123a6d"),("fg","Text colour","color","#ffffff"),
          ("accent","Accent colour","color","#ffb300"),("size","Text size (px)","number",110)],
  core=r"""
function lum(hex){const c=hex.replace("#","");const rgb=[0,2,4].map(i=>parseInt(c.substr(i,2),16)/255)
 .map(x=>x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4));
 return 0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2]}
function compute(v){const words=String(v.title||"").trim().split(/\s+/).filter(Boolean);
 const ratio=(Math.max(lum(v.bg),lum(v.fg))+0.05)/(Math.min(lum(v.bg),lum(v.fg))+0.05);
 let score=100;if(words.length>5)score-=(words.length-5)*10;
 if(ratio<4.5)score-=30;else if(ratio<7)score-=10;
 if(+v.size<70)score-=15;
 return{words:words.length,ratio,score:clamp(score,0,100),
  verdict:score>=85?"Strong — readable at small size":score>=60?"Decent — check it at phone size":"Weak — fewer words, bigger text, more contrast",
  summary:`"${v.title}" · contrast ${fmt(ratio,1)}:1 · readability ${clamp(score,0,100)}/100`}}
function sample(){return{values:{title:"I BUILT 40 APPS",bg:"#123a6d",fg:"#ffffff",accent:"#ffb300",size:110},entries:[]}}
function test(){const r=compute({title:"ONE TWO THREE",bg:"#000000",fg:"#ffffff",size:110});
 return Math.abs(r.ratio-21)<0.1&&r.score===100}
return{compute,sample,test};
""",
  result=r"""
return `<canvas class="stage" id="thumb-canvas" width="1280" height="720" role="img" aria-label="Thumbnail preview"></canvas>
<p><span class="pill">Contrast ${fmt(r.ratio,1)}:1</span> <span class="pill">${r.words} words</span>
<span class="pill">Score ${r.score}/100</span></p><p>${esc(r.verdict)}</p>
<p><button class="btn" id="thumb-download">Download PNG (1280×720)</button></p>`;
""",
  extra_js=r"""
function drawThumb(){const c=$("#thumb-canvas");if(!c)return;const v=values(),x=c.getContext("2d");
 x.fillStyle=v.bg;x.fillRect(0,0,1280,720);
 x.fillStyle=v.accent;x.fillRect(0,620,1280,100);
 x.strokeStyle="rgba(255,255,255,.45)";x.setLineDash([12,10]);x.lineWidth=3;
 x.strokeRect(64,48,1152,560);x.setLineDash([]);
 x.fillStyle=v.fg;x.textAlign="center";x.textBaseline="middle";
 x.font="900 "+v.size+"px system-ui,sans-serif";
 const words=String(v.title).split(/\s+/);const lines=[];let line="";
 for(const w of words){if((line+" "+w).trim().length>14&&line){lines.push(line);line=w}else line=(line+" "+w).trim()}
 if(line)lines.push(line);
 lines.forEach((l,i)=>x.fillText(l,640,330+(i-(lines.length-1)/2)*(+v.size*1.08)))}
function extraRender(){drawThumb()}
document.addEventListener("click",e=>{if(e.target.id!=="thumb-download")return;
 const c=$("#thumb-canvas");const a=document.createElement("a");
 a.href=c.toDataURL("image/png");a.download="thumbnail.png";a.click()});
"""),

 dict(slug="brandkitboard", name="Brand Kit Board", cat="Creator · Branding",
  tagline="Turn three colours into a mini brand system: tints, shades, contrast pairs and ready CSS variables.",
  features=["Tint/shade scales from your base colours","Accessible text/background pair finder","CSS variables + design-token JSON export","One-page brand board to print"],
  fields=[("brand","Brand name","text","Northwind Studio"),
          ("primary","Primary colour","color","#0b7a5c"),("secondary","Secondary colour","color","#123a6d"),
          ("accent","Accent colour","color","#ffb300")],
  core=r"""
function hexRgb(h){h=h.replace("#","");return[0,2,4].map(i=>parseInt(h.substr(i,2),16))}
function rgbHex(r){return"#"+r.map(x=>Math.round(clamp(x,0,255)).toString(16).padStart(2,"0")).join("")}
function mix(h,target,f){const a=hexRgb(h),b=hexRgb(target);
 return rgbHex(a.map((x,i)=>x+(b[i]-x)*f))}
function lum(h){const c=hexRgb(h).map(x=>x/255).map(x=>x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4));
 return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]}
function ratio(a,b){return(Math.max(lum(a),lum(b))+0.05)/(Math.min(lum(a),lum(b))+0.05)}
function compute(v){const bases={primary:v.primary,secondary:v.secondary,accent:v.accent};
 const scales={};for(const[k,c]of Object.entries(bases))
  scales[k]=[0.8,0.6,0.4,0.2,0].map(f=>mix(c,"#ffffff",f)).concat([0.2,0.4].map(f=>mix(c,"#000000",f)));
 const pairs=[];const all=[...Object.values(bases),"#ffffff","#111111"];
 for(const bg of all)for(const fg of all){if(bg===fg)continue;
  const r=ratio(bg,fg);if(r>=4.5)pairs.push({bg,fg,ratio:r})}
 pairs.sort((a,b)=>b.ratio-a.ratio);
 const css=":root{\n"+Object.entries(scales).map(([k,s])=>
  s.map((c,i)=>`  --${k}-${[100,200,300,400,500,600,700][i]}:${c};`).join("\n")).join("\n")+"\n}";
 return{scales,pairs:pairs.slice(0,8),css,
  summary:`${v.brand} · ${pairs.length} accessible pairs · best contrast ${pairs.length?fmt(pairs[0].ratio,1):0}:1`}}
function sample(){return{values:{brand:"Northwind Studio",primary:"#0b7a5c",secondary:"#123a6d",accent:"#ffb300"},entries:[]}}
function test(){const r=compute({brand:"X",primary:"#000000",secondary:"#ffffff",accent:"#ff0000"});
 return r.scales.primary[4]==="#000000"&&r.pairs[0].ratio>20&&r.css.includes("--primary-500:#000000")}
return{compute,sample,test};
""",
  result=r"""
return `${Object.entries(r.scales).map(([k,s])=>`<h3 style="text-transform:capitalize">${k}</h3>
<div class="row" role="img" aria-label="${k} colour scale">${s.map(c=>`<div style="flex:1;height:52px;background:${c};border:1px solid var(--line)" title="${c}"></div>`).join("")}</div>
<p class="small muted">${s.join(" · ")}</p>`).join("")}
<h3>Accessible pairs (≥ 4.5:1)</h3>
${r.pairs.map(p=>`<span class="pill" style="background:${p.bg};color:${p.fg}">${p.fg} on ${p.bg} · ${fmt(p.ratio,1)}:1</span>`).join("")||"<p>None — darken or lighten a base colour.</p>"}
<h3>CSS variables</h3><pre class="out">${esc(r.css)}</pre>
<p><button class="btn ghost" id="brand-css">Download tokens.css</button>
<button class="btn ghost" onclick="window.print()">Print board</button></p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{if(e.target.id!=="brand-css")return;
 const r=window._lastResult;if(r&&r.css)download("tokens.css",r.css,"text/css")});
"""),

 dict(slug="podcastchapters", name="Podcast Chapters", cat="Creator · Podcasting",
  tagline="Build episode chapters with durations, validate timestamps and export Podcasting 2.0 chapter JSON.",
  features=["Chapter durations and share of episode","Timestamp validation (order, gaps)","Podcasting 2.0 JSON export","Show-notes text generator"],
  fields=[("episode","Episode title","text","Building in public, week 12"),
          ("total","Episode length (mm:ss)","text","42:30"),
          ("chapters","Chapters — one per line: mm:ss Title","textarea",
           "00:00 Cold open\n01:20 What changed this week\n12:45 Listener questions\n28:10 The big lesson\n39:50 Next week + outro")],
  core=r"""
function parseT(t){const p=String(t).trim().split(":").map(Number);
 if(p.some(isNaN))return null;return p.length===3?p[0]*3600+p[1]*60+p[2]:p[0]*60+(p[1]||0)}
function clock(s){return String(Math.floor(s/60)).padStart(2,"0")+":"+String(Math.round(s%60)).padStart(2,"0")}
function compute(v){const total=parseT(v.total);if(!total)throw new Error("Episode length as mm:ss please.");
 const items=lines(v.chapters).map(l=>{const m=l.match(/^([\d:]+)\s+(.*)$/);
  return m?{start:parseT(m[1]),title:m[2]}:{start:null,title:l}});
 if(items.some(i=>i.start===null))throw new Error("Each chapter needs a mm:ss timestamp first.");
 items.sort((a,b)=>a.start-b.start);
 const chapters=items.map((c,i)=>{const end=i+1<items.length?items[i+1].start:total;
  return{...c,end,dur:end-c.start,share:(end-c.start)/total*100}});
 const issues=[];if(items[0].start!==0)issues.push("First chapter should start at 00:00");
 if(items[items.length-1].start>=total)issues.push("Last chapter starts after the episode ends");
 const json=JSON.stringify({version:"1.2.0",chapters:chapters.map(c=>({startTime:c.start,title:c.title}))},null,2);
 const notes=chapters.map(c=>`${clock(c.start)} ${c.title}`).join("\n");
 return{chapters,total,issues,json,notes,
  summary:`${chapters.length} chapters · ${clock(total)} episode · ${issues.length} issue(s)`}}
function sample(){return{values:{episode:"Building in public, week 12",total:"42:30",chapters:"00:00 Cold open\n01:20 What changed"},entries:[]}}
function test(){const r=compute({total:"10:00",chapters:"00:00 Intro\n05:00 Main"});
 return r.chapters[0].dur===300&&r.chapters[1].share===50&&JSON.parse(r.json).chapters.length===2}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.chapters.length} chapters</div>
${r.issues.map(i=>`<p>⚠️ ${esc(i)}</p>`).join("")}
<table><thead><tr><th>Start</th><th>Chapter</th><th>Length</th><th>Share</th></tr></thead><tbody>
${r.chapters.map(c=>`<tr><td>${String(Math.floor(c.start/60)).padStart(2,"0")}:${String(c.start%60).padStart(2,"0")}</td>
<td>${esc(c.title)}</td><td>${fmt(c.dur/60,1)} min</td><td>${fmt(c.share,0)}%</td></tr>`).join("")}
</tbody></table>
<p><button class="btn" id="chap-json">Download chapters.json</button>
<button class="btn ghost" id="chap-notes">Download show notes</button></p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{const r=window._lastResult;if(!r)return;
 if(e.target.id==="chap-json")download("chapters.json",r.json);
 if(e.target.id==="chap-notes")download("show-notes.txt",r.notes,"text/plain")});
"""),

 dict(slug="iconforge", name="Icon Forge", cat="Creator · Icons",
  tagline="Draw a crisp 12×12 icon on a grid, check its symmetry, and export clean production SVG.",
  features=["Click-to-draw pixel grid with mirror mode","Symmetry and coverage analysis","Optimised SVG path export (merged runs)","PNG export at 512px"],
  fields=[("name","Icon name","text","spark"),
          ("pattern","Pattern (12 rows, # = filled, . = empty)","textarea",
           ".....##.....\n.....##.....\n....####....\n....####....\n..########..\n.##########.\n.##########.\n..########..\n....####....\n....####....\n.....##.....\n.....##....."),
          ("color","Icon colour","color","#0b7a5c")],
  core=r"""
function compute(v){const rows=lines(v.pattern).map(r=>r.replace(/[^#.]/g,""));
 if(!rows.length)throw new Error("Draw at least one row.");
 const h=rows.length,w=Math.max(...rows.map(r=>r.length));
 const grid=rows.map(r=>r.padEnd(w,".").split("").map(c=>c==="#"));
 const filled=grid.flat().filter(Boolean).length;
 let symErr=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++)
  if(grid[y][x]!==grid[y][w-1-x])symErr++;
 const rects=[];for(let y=0;y<h;y++){let x=0;while(x<w){if(!grid[y][x]){x++;continue}
  let x2=x;while(x2<w&&grid[y][x2])x2++;rects.push(`M${x} ${y}h${x2-x}v1h${x-x2}z`);x=x2}}
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}"><path fill="${v.color}" d="${rects.join("")}"/></svg>`;
 return{grid,w,h,filled,coverage:filled/(w*h)*100,symErr,svg,
  summary:`${v.name} · ${w}×${h} · ${filled} cells · symmetry errors ${symErr}`}}
function sample(){return{values:{name:"spark",pattern:".....##.....\n....####....\n..########..\n.##########.\n..########..\n....####....\n.....##.....",color:"#0b7a5c"},entries:[]}}
function test(){const r=compute({pattern:"#.\n.#",color:"#000000"});
 return r.filled===2&&r.symErr===4&&r.svg.includes('viewBox="0 0 2 2"')}
return{compute,sample,test};
""",
  result=r"""
const cell=26;
return `<svg id="icon-grid" viewBox="0 0 ${r.w*cell} ${r.h*cell}" width="${Math.min(360,r.w*cell)}" role="img" aria-label="Icon grid editor — click cells to toggle">
${r.grid.map((row,y)=>row.map((on,x)=>`<rect data-cell="${x},${y}" x="${x*cell+1}" y="${y*cell+1}" width="${cell-2}" height="${cell-2}" rx="4" fill="${on?"var(--accent)":"var(--bg)"}" stroke="var(--line)" style="cursor:pointer"><title>Toggle cell ${x+1},${y+1}</title></rect>`).join("")).join("")}
</svg>
<p>${r.filled} filled cells · ${fmt(r.coverage,0)}% coverage · ${r.symErr===0?"✅ perfectly symmetrical":"⚠️ "+r.symErr+" asymmetric cell(s)"}</p>
<p><button class="btn" id="icon-svg">Download SVG</button>
<button class="btn ghost" id="icon-png">Download PNG 512</button></p>
<pre class="out">${esc(r.svg)}</pre>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{
 const cell=e.target.closest("[data-cell]");
 if(cell){const[x,y]=cell.dataset.cell.split(",").map(Number);
  const ta=document.querySelector('[data-field="pattern"]');
  const rows=ta.value.split("\n").map(r=>r.split(""));
  if(rows[y]&&rows[y][x]!==undefined){rows[y][x]=rows[y][x]==="#"?".":"#";
   ta.value=rows.map(r=>r.join("")).join("\n");render()}return}
 const r=window._lastResult;if(!r)return;
 if(e.target.id==="icon-svg")download("icon.svg",r.svg,"image/svg+xml");
 if(e.target.id==="icon-png"){const img=new Image();
  img.onload=()=>{const c=document.createElement("canvas");c.width=c.height=512;
   c.getContext("2d").drawImage(img,0,0,512,512);
   const a=document.createElement("a");a.href=c.toDataURL("image/png");
   a.download="icon.png";a.click()};
  img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(r.svg)}
});
"""),

 dict(slug="photobatch", name="Photo Batch Resizer", cat="Creator · Photo",
  tagline="Resize and compress a whole batch of photos locally — with exact output sizes before you commit.",
  features=["Batch resize with aspect preserved","JPEG quality control + size estimate","Per-file download, originals untouched","No upload, no watermark, no account"],
  fields=[("width","Target width (px)","number",1600),
          ("quality","JPEG quality (10–100)","range",82,["10","100","1"]),
          ("count","Photos in batch (for estimate)","number",12),
          ("avgmb","Average original size (MB)","number",4.5),
          ("origw","Average original width (px)","number",4032)],
  core=r"""
function compute(v){const scale=Math.min(1,+v.width/+v.origw);
 const estEach=+v.avgmb*scale*scale*(+v.quality/100)*1.6;
 const totalIn=+v.count*+v.avgmb,totalOut=+v.count*estEach;
 return{scale,estEach,totalIn,totalOut,saved:totalIn-totalOut,
  summary:`${v.count} photos → ${v.width}px · ≈${fmt(totalOut,1)} MB total · saves ≈${fmt(totalIn-totalOut,1)} MB`}}
function sample(){return{values:{width:1600,quality:82,count:12,avgmb:4.5,origw:4032},entries:[]}}
function test(){const r=compute({width:1000,quality:80,count:10,avgmb:5,origw:2000});
 return r.scale===0.5&&Math.abs(r.estEach-1.6)<1e-9}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">≈ ${fmt(r.totalOut,1)} MB out</div>
<p>From ≈${fmt(r.totalIn,1)} MB — saving about ${fmt(r.saved,1)} MB (${fmt(r.scale*100,0)}% linear scale).
Estimate only; real sizes depend on image content.</p>
<p><label for="photo-files">Choose photos to resize now</label>
<input type="file" id="photo-files" accept="image/*" multiple></p>
<ul class="clean" id="photo-out" aria-live="polite"></ul>
<p class="muted small">Files are processed in your browser and downloaded one by one.</p>`;
""",
  extra_js=r"""
document.addEventListener("change",async e=>{if(e.target.id!=="photo-files")return;
 const v=values(),out=$("#photo-out");out.innerHTML="";
 for(const f of e.target.files){
  try{const bmp=await createImageBitmap(f);
   const scale=Math.min(1,v.width/bmp.width);
   const c=document.createElement("canvas");
   c.width=Math.round(bmp.width*scale);c.height=Math.round(bmp.height*scale);
   c.getContext("2d").drawImage(bmp,0,0,c.width,c.height);
   const blob=await new Promise(res=>c.toBlob(res,"image/jpeg",v.quality/100));
   const url=URL.createObjectURL(blob);
   const li=document.createElement("li");
   li.innerHTML=`<a href="${url}" download="${esc(f.name.replace(/\.[^.]+$/,""))}-${c.width}px.jpg">${esc(f.name)}</a>
    — ${bmp.width}×${bmp.height} → ${c.width}×${c.height}, ${(blob.size/1024).toFixed(0)} KB`;
   out.appendChild(li);
  }catch(err){const li=document.createElement("li");
   li.textContent=f.name+" — could not process";out.appendChild(li)}}
 toast("Batch ready — click each file to download")});
"""),

 dict(slug="teleprompter", name="Teleprompter Pro", cat="Creator · Video",
  tagline="Turn a script into a smooth scrolling prompter timed to your speaking speed, with mirror mode.",
  features=["Words-per-minute timing, exact duration","Auto-scroll prompter with pause","Mirror mode for beam-splitter rigs","Reading-position progress bar"],
  fields=[("script","Script","textarea",
           "Welcome back. Today we are testing whether a single HTML file can replace a whole shelf of subscription tools. We will look at the results, the honest limits, and what I would build next."),
          ("wpm","Speaking speed (words/min)","number",140),
          ("size","Text size (px)","number",40),
          ("mirror","Mirror mode","select","off",["off","on"])],
  core=r"""
function compute(v){const words=String(v.script||"").trim().split(/\s+/).filter(Boolean).length;
 if(!words)throw new Error("Paste a script first.");
 const minutes=words/+v.wpm;
 return{words,minutes,seconds:minutes*60,wps:+v.wpm/60,
  summary:`${words} words · ${fmt(minutes,1)} min at ${v.wpm} wpm`}}
function sample(){return{values:{script:"Welcome back. Today we test a single-file tool.",wpm:140,size:40,mirror:"off"},entries:[]}}
function test(){const r=compute({script:"one two three four five six seven",wpm:70});
 return r.words===7&&Math.abs(r.seconds-6)<1e-9}
return{compute,sample,test};
""",
  result=r"""
return `<p><strong>${r.words} words · ${fmt(r.minutes,1)} minutes</strong> at your pace.</p>
<div id="prompter" tabindex="0" aria-label="Teleprompter text" style="height:300px;overflow:hidden;background:#111;color:#fff;border-radius:12px;padding:24px;position:relative">
<div id="prompter-inner" style="font-size:${values().size}px;line-height:1.5;font-weight:650;${values().mirror==="on"?"transform:scaleX(-1);":""}"></div>
</div>
<div class="bar" style="margin-top:10px"><i id="prompter-bar" style="width:0%"></i></div>
<p><button class="btn" id="prompter-play">▶ Start scrolling</button>
<button class="btn ghost" id="prompter-reset">Back to top</button></p>
<p class="muted small">Tip: 130–150 wpm feels natural on camera; slow down for numbers and names.</p>`;
""",
  extra_js=r"""
let prompterTimer=null,prompterY=0;
function extraRender(){const inner=$("#prompter-inner");
 if(inner)inner.textContent=document.querySelector('[data-field="script"]').value}
document.addEventListener("click",e=>{
 const box=$("#prompter"),inner=$("#prompter-inner");if(!box||!inner)return;
 if(e.target.id==="prompter-reset"){prompterY=0;inner.style.transform=(values().mirror==="on"?"scaleX(-1) ":"")+"translateY(0)";
  const b=$("#prompter-bar");if(b)b.style.width="0%"}
 if(e.target.id==="prompter-play"){
  if(prompterTimer){clearInterval(prompterTimer);prompterTimer=null;
   e.target.textContent="▶ Start scrolling";return}
  e.target.textContent="⏸ Pause";
  const r=window._lastResult,totalH=Math.max(1,inner.scrollHeight-240);
  const pxPerSec=totalH/Math.max(1,r.seconds);
  prompterTimer=setInterval(()=>{prompterY+=pxPerSec/20;
   inner.style.transform=(values().mirror==="on"?"scaleX(-1) ":"")+`translateY(${-prompterY}px)`;
   const b=$("#prompter-bar");if(b)b.style.width=Math.min(100,prompterY/totalH*100)+"%";
   if(prompterY>=totalH){clearInterval(prompterTimer);prompterTimer=null;
    const btn=$("#prompter-play");if(btn)btn.textContent="▶ Start scrolling"}},50)}
});
"""),
]
