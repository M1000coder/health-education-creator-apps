#!/usr/bin/env python3
"""Wave 5 — Accessibility & inclusion. Original code, MIT."""

APPS = [
 dict(slug="easyreadstudio", name="EasyRead Studio", cat="Accessibility · Plain language",
  tagline="Make text genuinely easier to read: reading-ease score, long-sentence finder and a large-print preview.",
  features=["Flesch reading-ease estimate","Sentences over 20 words highlighted","Passive-voice and jargon counters","Adjustable large-print preview + speech"],
  fields=[("text","Text to simplify","textarea",
           "The implementation of the aforementioned procedure was undertaken by the department in order to facilitate the optimisation of resource allocation across all operational units. It is important to note that utilisation of the new system will commence at the beginning of the subsequent fiscal period."),
          ("size","Preview text size (px)","range",22,["16","40","1"])],
  core=r"""
function syllables(w){w=w.toLowerCase().replace(/[^a-zà-ÿ]/g,"");if(w.length<=3)return 1;
 return Math.max(1,(w.match(/[aeiouyàâéèêëîïôöùûü]+/g)||[]).length)}
function compute(v){const text=String(v.text||"");
 const sentences=text.split(/[.!?]+/).map(s=>s.trim()).filter(Boolean);
 const words=text.trim().split(/\s+/).filter(Boolean);
 if(words.length<5)throw new Error("Paste a few sentences first.");
 const syl=words.reduce((a,w)=>a+syllables(w),0);
 const flesch=clamp(Math.round(206.835-1.015*(words.length/sentences.length)-84.6*(syl/words.length)),0,100);
 const long=sentences.map(s=>({s,n:s.split(/\s+/).length})).filter(x=>x.n>20);
 const passive=(text.match(/\b(is|are|was|were|be|been)\s+\w+ed\b/gi)||[]).length;
 const jargon=["utilise","utilize","facilitate","aforementioned","subsequent","commence","in order to","optimisation","implementation"]
  .filter(j=>text.toLowerCase().includes(j));
 const level=flesch>=70?"Easy — most readers":flesch>=50?"Moderate — secondary school":flesch>=30?"Hard — university level":"Very hard — rewrite recommended";
 return{words:words.length,sentences:sentences.length,flesch,long,passive,jargon,level,
  avgLen:words.length/sentences.length,
  summary:`Reading ease ${flesch}/100 (${level}) · ${long.length} long sentence(s)`}}
function sample(){return{values:{text:"The cat sat on the mat. It was warm and soft.",size:22},entries:[]}}
function test(){const easy=compute({text:"The cat sat. The dog ran fast. We had fun all day long."});
 const hard=compute({text:"The implementation of the aforementioned procedure was undertaken by the department in order to facilitate optimisation."});
 return easy.flesch>hard.flesch&&hard.jargon.length>=2}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.flesch}/100 reading ease</div>
<p>${esc(r.level)} · ${r.words} words · ${r.sentences} sentences · avg ${fmt(r.avgLen,0)} words/sentence</p>
<p><span class="pill">${r.long.length} sentence(s) over 20 words</span>
<span class="pill">${r.passive} passive construction(s)</span>
<span class="pill">jargon: ${r.jargon.join(", ")||"none"}</span></p>
${r.long.length?`<h3>Split these first</h3><ul>${r.long.map(l=>`<li>(${l.n} words) ${esc(l.s)}</li>`).join("")}</ul>`:""}
<h3>Large-print preview</h3>
<div style="font-size:${values().size}px;line-height:1.6;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:18px">${esc(document.querySelector('[data-field="text"]').value)}</div>
<p><button class="btn ghost" id="easy-speak">🔊 Read aloud</button></p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{if(e.target.id!=="easy-speak")return;
 if(!("speechSynthesis"in window)){toast("Speech not available in this browser");return}
 speechSynthesis.cancel();
 speechSynthesis.speak(new SpeechSynthesisUtterance(
  document.querySelector('[data-field="text"]').value))});
"""),

 dict(slug="colorvisionsim", name="Colour Vision Simulator", cat="Accessibility · Colour",
  tagline="See your palette through deuteranopia, protanopia and tritanopia — and find colours that collide.",
  features=["Matrix-based colour-vision simulation","Confusable-pair detection with distances","Before/after swatch comparison","Fix suggestions: add labels, icons, patterns"],
  fields=[("palette","Palette (hex colours, comma separated)","text","#e53935, #43a047, #1e88e5, #fdd835, #8e24aa, #fb8c00"),
          ("type","Simulation","select","deuteranopia",["deuteranopia","protanopia","tritanopia","achromatopsia"])],
  core=r"""
const MATRICES={deuteranopia:[0.625,0.375,0,0.7,0.3,0,0,0.3,0.7],
 protanopia:[0.567,0.433,0,0.558,0.442,0,0,0.242,0.758],
 tritanopia:[0.95,0.05,0,0,0.433,0.567,0,0.475,0.525],
 achromatopsia:[0.299,0.587,0.114,0.299,0.587,0.114,0.299,0.587,0.114]};
function hexRgb(h){h=h.replace("#","");return[0,2,4].map(i=>parseInt(h.substr(i,2),16))}
function rgbHex(r){return"#"+r.map(x=>Math.round(clamp(x,0,255)).toString(16).padStart(2,"0")).join("")}
function simulate(hex,type){const[r,g,b]=hexRgb(hex),m=MATRICES[type];
 return rgbHex([m[0]*r+m[1]*g+m[2]*b,m[3]*r+m[4]*g+m[5]*b,m[6]*r+m[7]*g+m[8]*b])}
function dist(a,b){const x=hexRgb(a),y=hexRgb(b);
 return Math.sqrt(x.reduce((s,_,i)=>s+(x[i]-y[i])**2,0))}
function compute(v){const colors=String(v.palette).split(/[,\s]+/).filter(c=>/^#[0-9a-f]{6}$/i.test(c));
 if(colors.length<2)throw new Error("Give at least two #rrggbb colours.");
 const sim=colors.map(c=>({orig:c,sim:simulate(c,v.type)}));
 const confusable=[];
 for(let i=0;i<sim.length;i++)for(let j=i+1;j<sim.length;j++){
  const d=dist(sim[i].sim,sim[j].sim);
  if(d<60)confusable.push({a:sim[i].orig,b:sim[j].orig,d:Math.round(d)})}
 return{sim,confusable,type:v.type,
  summary:`${colors.length} colours under ${v.type} · ${confusable.length} confusable pair(s)`}}
function sample(){return{values:{palette:"#e53935, #43a047, #1e88e5",type:"deuteranopia"},entries:[]}}
function test(){const r=compute({palette:"#ff0000, #00ff00",type:"achromatopsia"});
 return r.sim.length===2&&r.sim[0].sim.startsWith("#")&&compute({palette:"#000000, #ffffff",type:"protanopia"}).confusable.length===0}
return{compute,sample,test};
""",
  result=r"""
return `<div class="row">${r.sim.map(c=>`<div style="flex:1;text-align:center">
<div style="height:56px;background:${c.orig};border:1px solid var(--line);border-radius:8px 8px 0 0" title="Original ${c.orig}"></div>
<div style="height:56px;background:${c.sim};border:1px solid var(--line);border-top:none;border-radius:0 0 8px 8px" title="Simulated ${c.sim}"></div>
<span class="small">${c.orig}<br>↓ ${c.sim}</span></div>`).join("")}</div>
<p class="muted small">Top: original · bottom: as seen with ${esc(r.type)} (approximation).</p>
${r.confusable.length?`<h3>⚠️ Confusable pairs</h3><ul>${r.confusable.map(p=>`<li>${p.a} vs ${p.b} — distance ${p.d} (under 60 is risky)</li>`).join("")}</ul>
<p>Fix: never encode meaning by colour alone — add labels, icons or patterns.</p>`
:"<p>✅ No confusable pairs at the 60-distance threshold.</p>"}`;
"""),

 dict(slug="captionquality", name="Caption Quality Checker", cat="Accessibility · Captions",
  tagline="Audit captions against broadcast-style rules: reading speed, line length, duration and gaps.",
  features=["CPS and words-per-minute per cue","Line-length and duration rules","Pass rate with worst offenders first","Fix list you can apply in your editor"],
  fields=[("cues","Cues — one per line: start-end seconds | caption text","textarea",
           "0-2.5 | Welcome to the show.\n2.8-4.0 | Today we test captions that move far too quickly for anyone to read comfortably.\n4.4-7.0 | This one gives you time.\n7.2-7.9 | Blink and miss it"),
          ("maxcps","Max characters per second","number",20),
          ("maxline","Max characters per line","number",42)],
  core=r"""
function compute(v){const cues=lines(v.cues).map(l=>{
 const[range,...rest]=l.split("|");const[a,b]=range.split("-").map(Number);
 const text=rest.join("|").trim();const dur=(b||0)-(a||0);
 const cps=dur>0?text.length/dur:999;
 const issues=[];if(cps>+v.maxcps)issues.push(`${fmt(cps,0)} cps > ${v.maxcps}`);
 if(text.length>+v.maxline*2)issues.push("needs 3+ lines");
 if(dur<1)issues.push("under 1s on screen");
 return{start:a,end:b,text,dur,cps,issues,pass:issues.length===0}});
 if(!cues.length)throw new Error("Add at least one cue.");
 const passed=cues.filter(c=>c.pass).length;
 return{cues,passed,rate:Math.round(passed/cues.length*100),
  worst:[...cues].sort((a,b)=>b.cps-a.cps)[0],
  summary:`${passed}/${cues.length} cues pass (${Math.round(passed/cues.length*100)}%) · fastest ${fmt(Math.max(...cues.map(c=>c.cps)),0)} cps`}}
function sample(){return{values:{cues:"0-2.5 | Welcome to the show.",maxcps:20,maxline:42},entries:[]}}
function test(){const r=compute({cues:"0-1 | This caption is definitely far too fast to read\n2-5 | This one is fine.",maxcps:20,maxline:42});
 return r.passed===1&&r.rate===50}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.rate}% pass</div>
<p>${r.passed} of ${r.cues.length} cues meet the rules. Fastest: “${esc(r.worst.text)}” at ${fmt(r.worst.cps,0)} cps.</p>
<table><thead><tr><th>When</th><th>Caption</th><th>CPS</th><th>Verdict</th></tr></thead><tbody>
${r.cues.map(c=>`<tr><td>${c.start}–${c.end}s</td><td>${esc(c.text)}</td><td>${fmt(c.cps,0)}</td>
<td>${c.pass?"✅ pass":"⚠️ "+esc(c.issues.join("; "))}</td></tr>`).join("")}
</tbody></table><p class="muted small">Rules of thumb: ≤20 cps, ≤42 chars/line, ≥1s per cue, speaker changes on new lines.</p>`;
"""),

 dict(slug="keyboardnavaudit", name="Keyboard Nav Audit", cat="Accessibility · Web",
  tagline="Paste HTML and audit its keyboard journey: focus order, tabindex traps, missing labels and alt text.",
  features=["Focusable-element inventory in tab order","Positive-tabindex and click-only div detection","Label / alt / heading checks","Score with a fix list"],
  fields=[("html","HTML to audit (paste a page fragment)","textarea",
           '<h1>Checkout</h1>\n<form>\n<label for="email">Email</label>\n<input id="email" type="email">\n<input type="text" placeholder="Name">\n<div onclick="pay()">Pay now</div>\n<img src="card.png">\n<button tabindex="3">Help</button>\n<a href="/terms">Terms</a>\n</form>')],
  core=r"""
function compute(v){const html=String(v.html||"");
 if(html.length<10)throw new Error("Paste some HTML first.");
 const focusable=[...html.matchAll(/<(a|button|input|select|textarea)\b[^>]*>/gi)]
  .map(m=>({tag:m[1].toLowerCase(),raw:m[0],
   tabindex:(m[0].match(/tabindex="(-?\d+)"/)||[])[1]}));
 const issues=[];
 focusable.forEach(f=>{if(f.tabindex&&Number(f.tabindex)>0)
  issues.push(`Positive tabindex="${f.tabindex}" on <${f.tag}> breaks natural order`)});
 const clickDivs=(html.match(/<(div|span)\b[^>]*onclick/gi)||[]).length;
 if(clickDivs)issues.push(`${clickDivs} clickable <div>/<span> — not keyboard reachable; use <button>`);
 const imgs=[...html.matchAll(/<img\b[^>]*>/gi)];
 const noAlt=imgs.filter(m=>!/alt\s*=/.test(m[0])).length;
 if(noAlt)issues.push(`${noAlt} image(s) without alt attribute`);
 const inputs=[...html.matchAll(/<input\b[^>]*>/gi)];
 const ids=new Set([...html.matchAll(/<label[^>]*for="([^"]+)"/gi)].map(m=>m[1]));
 const unlabelled=inputs.filter(m=>{const id=(m[0].match(/id="([^"]+)"/)||[])[1];
  return!/type="(hidden|submit|button)"/.test(m[0])&&!(id&&ids.has(id))&&!/aria-label/.test(m[0])}).length;
 if(unlabelled)issues.push(`${unlabelled} input(s) without a <label> or aria-label`);
 const headings=[...html.matchAll(/<h([1-6])/gi)].map(m=>Number(m[1]));
 for(let i=1;i<headings.length;i++)if(headings[i]>headings[i-1]+1)
  issues.push(`Heading jumps h${headings[i-1]} → h${headings[i]}`);
 const score=clamp(100-issues.length*15,0,100);
 return{focusable,issues,score,clickDivs,noAlt,unlabelled,
  summary:`Score ${score}/100 · ${focusable.length} focusable · ${issues.length} issue(s)`}}
function sample(){return{values:{html:'<label for="e">Email</label><input id="e"><button>Send</button>'},entries:[]}}
function test(){const good=compute({html:'<h1>T</h1><label for="e">E</label><input id="e"><button>Go</button>'});
 const bad=compute({html:'<div onclick="x()">Pay</div><img src="a.png"><input type="text">'});
 return good.score===100&&bad.issues.length===3}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.score}/100</div>
<p>${r.focusable.length} keyboard-focusable element(s) in DOM order:
${r.focusable.map(f=>`<span class="pill">${f.tag}${f.tabindex?" tabindex="+f.tabindex:""}</span>`).join("")||"none"}</p>
${r.issues.length?`<h3>Fix list</h3><ul>${r.issues.map(i=>`<li>⚠️ ${esc(i)}</li>`).join("")}</ul>`
:"<p>✅ No issues found by these checks. Still tab through it yourself — focus must be visible.</p>"}
<p class="muted small">Static checks only: they can't see focus styles or JavaScript traps. Pair with a real keyboard test.</p>`;
"""),

 dict(slug="fingerspelling", name="Fingerspelling Trainer", cat="Accessibility · Sign language",
  tagline="Learn the manual alphabet with handshape descriptions, word drills and a scored letter quiz.",
  features=["A–Z handshape mnemonics (ASL alphabet)","Word-to-letters breakdown","Scored quiz: description → letter","Honest scope: alphabet only, not full sign language"],
  disclaimer="Fingerspelling is one small part of sign languages, which are full languages with their own grammar. Learn from Deaf teachers for real fluency.",
  fields=[("word","Word to fingerspell","text","HELLO")],
  core=r"""
const SHAPES={A:"Fist, thumb resting against the side",B:"Four fingers up together, thumb across palm",
C:"Curved hand like holding a cup",D:"Index up, other fingers touch thumb in a circle",
E:"Fingers curled tight, thumb tucked under",F:"Index and thumb touch, three fingers up",
G:"Index pointing sideways, thumb parallel",H:"Index and middle pointing sideways together",
I:"Pinky up, fist closed",J:"Pinky up, draw a J in the air",
K:"Index and middle up in a V, thumb between them",L:"Thumb and index make an L",
M:"Three fingers folded over the thumb",N:"Two fingers folded over the thumb",
O:"Fingertips meet thumb in an O",P:"Like K but pointing down",
Q:"Like G but pointing down",R:"Index and middle crossed",
S:"Fist, thumb across the fingers",T:"Fist, thumb poking between index and middle",
U:"Index and middle up together",V:"Index and middle in a V",
W:"Three fingers up spread",X:"Index hooked like a claw",
Y:"Thumb and pinky out, middle fingers folded",Z:"Index draws a Z in the air"};
function compute(v){const letters=String(v.word||"").toUpperCase().replace(/[^A-Z]/g,"").split("");
 if(!letters.length)throw new Error("Type a word using letters A–Z.");
 return{letters,items:letters.map(l=>({letter:l,shape:SHAPES[l]})),
  summary:`${letters.join("-")} · ${letters.length} letters`}}
function sample(){return{values:{word:"HELLO"},entries:[]}}
function test(){const r=compute({word:"Hi!"});
 return r.letters.join("")==="HI"&&r.items[0].shape.includes("sideways")}
return{compute,sample,test,SHAPES};
""",
  result=r"""
return `<div class="row">${r.items.map(i=>`<div style="flex:1 1 90px;text-align:center;border:1px solid var(--line);border-radius:12px;padding:12px">
<div class="stat">${i.letter}</div><span class="small muted">${esc(i.shape)}</span></div>`).join("")}</div>
<p style="margin-top:14px"><button class="btn" id="finger-quiz">🎲 Quiz: which letter is this?</button></p>
<p id="finger-q" aria-live="polite"></p>
<div id="finger-answers" class="row" style="flex-wrap:wrap"></div>
<p class="muted small" id="finger-score">Quiz score: 0 / 0</p>`;
""",
  extra_js=r"""
let fingerAnswer=null,fingerScore=[0,0];
document.addEventListener("click",e=>{
 if(e.target.id==="finger-quiz"){const letters=Object.keys(Core.SHAPES);
  fingerAnswer=letters[Math.floor(Math.random()*26)];
  $("#finger-q").textContent="Handshape: "+Core.SHAPES[fingerAnswer];
  const opts=new Set([fingerAnswer]);
  while(opts.size<4)opts.add(letters[Math.floor(Math.random()*26)]);
  $("#finger-answers").innerHTML=[...opts].sort()
   .map(l=>`<button class="btn ghost" data-finger="${l}" style="flex:1">${l}</button>`).join("")}
 const b=e.target.closest("[data-finger]");
 if(b&&fingerAnswer){fingerScore[1]++;
  const ok=b.dataset.finger===fingerAnswer;if(ok)fingerScore[0]++;
  toast(ok?"✅ Correct — "+fingerAnswer:"It was "+fingerAnswer);
  $("#finger-score").textContent=`Quiz score: ${fingerScore[0]} / ${fingerScore[1]}`;
  fingerAnswer=null}
});
"""),

 dict(slug="accessibledoc", name="Accessible Doc Converter", cat="Accessibility · Documents",
  tagline="Convert Markdown into semantic, screen-reader-friendly HTML with a table of contents and structure checks.",
  features=["Semantic HTML (headings, lists, landmarks)","Automatic linked table of contents","Heading-order and alt-text validation","Downloadable standalone .html file"],
  fields=[("md","Markdown document","textarea",
           "# Annual report\n\nWelcome to the **2026** report.\n\n## Highlights\n\n- Revenue grew\n- Team doubled\n\n## Details\n\nRead the [full data](https://example.org) or see the chart below.\n\n![Bar chart of quarterly revenue](chart.png)\n\n### Risks\n\nSupply remains tight."),
          ("title","Document title","text","Annual report 2026")],
  core=r"""
function inline(s){return esc(s)
 .replace(/!\[([^\]]*)\]\(([^)]+)\)/g,'<img src="$2" alt="$1">')
 .replace(/\[([^\]]+)\]\(([^)]+)\)/g,'<a href="$2">$1</a>')
 .replace(/\*\*([^*]+)\*\*/g,"<strong>$1</strong>")
 .replace(/\*([^*]+)\*/g,"<em>$1</em>")}
function compute(v){const ls=String(v.md||"").split("\n");
 const toc=[],issues=[];let html="",inList=false,lastLevel=0;
 const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,"-");
 for(const line of ls){const h=line.match(/^(#{1,6})\s+(.*)/);
  const li=line.match(/^\s*[-*]\s+(.*)/);
  if(h){if(inList){html+="</ul>";inList=false}
   const level=h[1].length,text=h[2].trim(),id=slug(text);
   if(level>lastLevel+1&&lastLevel>0)issues.push(`Heading jumps h${lastLevel} → h${level} ("${text}")`);
   lastLevel=level;toc.push({level,text,id});
   html+=`<h${level} id="${id}">${inline(text)}</h${level}>`}
  else if(li){if(!inList){html+="<ul>";inList=true}html+=`<li>${inline(li[1])}</li>`}
  else if(line.trim()){if(inList){html+="</ul>";inList=false}
   if(/!\[\]\([^)]+\)/.test(line))issues.push("Image with empty alt text");
   html+=`<p>${inline(line.trim())}</p>`}}
 if(inList)html+="</ul>";
 if(!toc.length)issues.push("No headings — screen-reader users navigate by headings");
 if(toc.filter(t=>t.level===1).length!==1)issues.push("Use exactly one h1");
 const tocHtml="<nav aria-label=\"Table of contents\"><ul>"+
  toc.map(t=>`<li style="margin-left:${(t.level-1)*18}px"><a href="#${t.id}">${esc(t.text)}</a></li>`).join("")+"</ul></nav>";
 const doc=`<!DOCTYPE html>\n<html lang="en">\n<head><meta charset="utf-8">\n<title>${esc(v.title)}</title></head>\n<body>\n<main>\n${tocHtml}\n${html}\n</main>\n</body>\n</html>`;
 return{toc,issues,html,tocHtml,doc,
  summary:`${toc.length} headings · ${issues.length} structure issue(s)`}}
function sample(){return{values:{md:"# Title\n\nHello **world**.",title:"Doc"},entries:[]}}
function test(){const r=compute({md:"# A\n\n## B\n\n- one\n- two\n\n![](x.png)",title:"T"});
 return r.toc.length===2&&r.html.includes("<ul>")&&r.issues.some(i=>i.includes("alt"))}
return{compute,sample,test};
""",
  result=r"""
return `<p>${r.toc.length} headings · ${r.issues.length?r.issues.map(i=>"⚠️ "+esc(i)).join("<br>"):"✅ structure looks clean"}</p>
<h3>Preview</h3><div style="border:1px solid var(--line);border-radius:12px;padding:16px;background:var(--bg)">${r.tocHtml}${r.html}</div>
<p><button class="btn" id="doc-download">Download accessible HTML</button></p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{if(e.target.id!=="doc-download")return;
 const r=window._lastResult;if(r&&r.doc)download("document.html",r.doc,"text/html")});
"""),

 dict(slug="sensoryplanner", name="Sensory-Friendly Planner", cat="Accessibility · Neurodiversity",
  tagline="Budget the day's sensory load like energy: spot overload windows and place recovery breaks before them.",
  features=["Sensory-load curve across the day","Overload window detection","Recovery-break placement suggestions","Load budget you set yourself"],
  disclaimer="Personal planning aid based on your own ratings — not a clinical tool. Your thresholds are yours; adjust freely.",
  fields=[("activities","Activities — one per line: name | minutes | sensory load 1-5","textarea",
           "Commute (busy train) | 45 | 4\nTeam meeting | 60 | 3\nFocused work, headphones | 90 | 1\nOpen-plan lunch | 45 | 5\nFocused work | 90 | 1\nSupermarket | 40 | 4\nQuiet evening at home | 120 | 1"),
          ("budget","Daily load budget (points)","number",900),
          ("threshold","Overload threshold (rolling 2h points)","number",420)],
  core=r"""
function compute(v){const items=lines(v.activities).map(l=>{
 const[name,mins,load]=l.split("|").map(x=>(x||"").trim());
 const m=Number(mins)||0,ld=clamp(Number(load)||1,1,5);
 return{name:name||"Activity",mins:m,load:ld,points:m*ld}});
 if(!items.length)throw new Error("Add at least one activity.");
 let t=0;items.forEach(i=>{i.start=t;t+=i.mins;i.end=t});
 const totalPoints=items.reduce((a,i)=>a+i.points,0);
 const windows=[];
 for(let s=0;s<t;s+=30){let pts=0;
  items.forEach(i=>{const overlap=Math.max(0,Math.min(i.end,s+120)-Math.max(i.start,s));
   pts+=overlap*i.load});
  if(pts>+v.threshold)windows.push({from:s,pts})}
 const peak=items.reduce((a,i)=>i.load>a.load?i:a,items[0]);
 const recovery=items.filter(i=>i.load<=1).reduce((a,i)=>a+i.mins,0);
 return{items,totalPoints,totalMins:t,windows,peak,recovery,
  over:totalPoints>+v.budget,
  summary:`${totalPoints} load points (budget ${v.budget}) · ${windows.length} overload window(s) · ${recovery} min recovery`}}
function sample(){return{values:{activities:"Commute | 45 | 4\nQuiet work | 90 | 1",budget:900,threshold:420},entries:[]}}
function test(){const r=compute({activities:"Loud | 120 | 5\nQuiet | 60 | 1",budget:500,threshold:400});
 return r.totalPoints===660&&r.over===true&&r.windows.length>0&&r.recovery===60}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.totalPoints} load points</div>
<p>${r.over?"⚠️ Over your budget — swap a high-load block or add recovery.":"✅ Within your budget."}
Peak: ${esc(r.peak.name)} (load ${r.peak.load}/5) · recovery time ${r.recovery} min</p>
${r.windows.length?`<p><strong>Overload windows</strong> (rolling 2h): ${r.windows.map(w=>`from +${w.from} min (${w.pts} pts)`).join(", ")} — place a quiet break before these.</p>`:"<p>No 2-hour window crosses your threshold.</p>"}
<table><thead><tr><th>Activity</th><th>Minutes</th><th>Load</th><th>Points</th></tr></thead><tbody>
${r.items.map(i=>`<tr><td>${esc(i.name)}</td><td>${i.mins}</td><td>${"●".repeat(i.load)}${"○".repeat(5-i.load)}</td>
<td><div class="bar" style="min-width:80px"><i style="width:${i.points/Math.max(...r.items.map(x=>x.points))*100}%"></i></div>${i.points}</td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="voicepad", name="Voice Control Pad", cat="Accessibility · Voice & motor",
  tagline="Big-target command pad with speech output and optional voice input — built for hands-free moments.",
  features=["Extra-large touch targets (motor-friendly)","Tap-to-speak phrases (text-to-speech)","Optional voice commands with fuzzy matching","Custom phrase board, saved locally"],
  api_note="Voice input uses your browser's speech recognition when available; every command also works by tap, fully offline.",
  fields=[("phrases","Phrases — one per line: label | spoken text","textarea",
           "Yes | Yes please\nNo | No thank you\nWater | Could I have some water please\nHelp | I need help please\nBreak | I need a break\nCall | Please call my contact")],
  core=r"""
function normalize(s){return String(s||"").toLowerCase().replace(/[^a-zà-ÿ0-9 ]/g,"").trim()}
function similarity(a,b){a=normalize(a);b=normalize(b);
 if(!a||!b)return 0;if(a===b)return 1;
 const wa=new Set(a.split(/\s+/)),wb=new Set(b.split(/\s+/));
 const hit=[...wa].filter(w=>wb.has(w)).length;
 return hit/Math.max(wa.size,wb.size)}
function compute(v){const items=lines(v.phrases).map(l=>{
 const[label,...rest]=l.split("|");
 return{label:(label||"").trim(),text:(rest.join("|")||label||"").trim()}});
 if(!items.length)throw new Error("Add at least one phrase.");
 return{items,summary:`${items.length} phrases on the pad`}}
function match(items,heard){let best=null,bestScore=0;
 items.forEach(i=>{const s=Math.max(similarity(heard,i.label),similarity(heard,i.text));
  if(s>bestScore){bestScore=s;best=i}});
 return bestScore>=0.4?{item:best,score:bestScore}:null}
function sample(){return{values:{phrases:"Yes | Yes please\nWater | Could I have some water please"},entries:[]}}
function test(){const r=compute({phrases:"Water | I need water\nHelp | Help me"});
 const m=match(r.items,"water please");
 return r.items.length===2&&m&&m.item.label==="Water"&&match(r.items,"banana")==null}
return{compute,sample,test,match};
""",
  result=r"""
return `<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(150px,1fr))">
${r.items.map((i,idx)=>`<button class="btn bigbtn" data-say="${idx}" aria-label="Say: ${esc(i.text)}">${esc(i.label)}</button>`).join("")}
</div>
<p style="margin-top:14px"><button class="btn ghost bigbtn" id="voice-listen">🎙️ Listen for a command</button></p>
<p class="muted" id="voice-out" aria-live="polite">Tap a phrase to speak it aloud, or use voice input if your browser supports it.</p>`;
""",
  extra_js=r"""
function speak(text){if(!("speechSynthesis"in window)){toast("Speech output not available here");return}
 speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance(text))}
document.addEventListener("click",e=>{
 const b=e.target.closest("[data-say]");
 if(b){const r=window._lastResult;const item=r.items[Number(b.dataset.say)];
  if(item){speak(item.text);const o=$("#voice-out");if(o)o.textContent="Speaking: "+item.text}return}
 if(e.target.id==="voice-listen"){
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  const out=$("#voice-out");
  if(!SR){if(out)out.textContent="Voice input isn't supported in this browser — tapping works fully offline.";return}
  const rec=new SR();rec.lang="en-US";if(out)out.textContent="Listening…";
  rec.onresult=ev=>{const heard=ev.results[0][0].transcript;
   const m=Core.match(window._lastResult.items,heard);
   if(m){if(out)out.textContent=`Heard "${heard}" → ${m.item.label}`;speak(m.item.text)}
   else if(out)out.textContent=`Heard "${heard}" — no matching phrase.`};
  rec.onerror=()=>{if(out)out.textContent="Microphone unavailable — tapping still works."};
  rec.start()}
});
"""),
]
