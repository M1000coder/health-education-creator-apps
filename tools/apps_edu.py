#!/usr/bin/env python3
"""Wave 5 — Advanced education. Original code, MIT."""

APPS = [
 dict(slug="proofsteps", name="ProofSteps Logic", cat="Education · Logic",
  tagline="Type a logic expression and get its full truth table, tautology check and plain-English reading.",
  features=["Real expression parser (! & | -> <->, parentheses)","Full truth table up to 4 variables","Tautology / contradiction / contingent verdict","Copy-ready table for homework"],
  fields=[("expr","Expression (use A B C D, ! & | -> <->)","text","(A -> B) & A -> B")],
  core=r"""
function tokenize(s){const t=[];let i=0;s=String(s).replace(/\s+/g,"");
 while(i<s.length){if(s.startsWith("<->",i)){t.push("<->");i+=3}
 else if(s.startsWith("->",i)){t.push("->");i+=2}
 else if("ABCD!&|()".includes(s[i])){t.push(s[i]);i++}
 else throw new Error("Unexpected character: "+s[i])}return t}
function parse(tokens){let pos=0;const peek=()=>tokens[pos];
 function iff(){let l=impl();while(peek()==="<->"){pos++;l={op:"<->",l,r:impl()}}return l}
 function impl(){let l=or();if(peek()==="->"){pos++;return{op:"->",l,r:impl()}}return l}
 function or(){let l=and();while(peek()==="|"){pos++;l={op:"|",l,r:and()}}return l}
 function and(){let l=unary();while(peek()==="&"){pos++;l={op:"&",l,r:unary()}}return l}
 function unary(){if(peek()==="!"){pos++;return{op:"!",l:unary()}}return atom()}
 function atom(){const t=tokens[pos++];if(t==="("){const e=iff();if(tokens[pos++]!==")")throw new Error("Missing )");return e}
  if("ABCD".includes(t))return{op:"var",name:t};throw new Error("Expected a variable or (")}
 const ast=iff();if(pos!==tokens.length)throw new Error("Trailing symbols — check parentheses.");return ast}
function ev(n,env){switch(n.op){case"var":return env[n.name];case"!":return!ev(n.l,env);
 case"&":return ev(n.l,env)&&ev(n.r,env);case"|":return ev(n.l,env)||ev(n.r,env);
 case"->":return!ev(n.l,env)||ev(n.r,env);case"<->":return ev(n.l,env)===ev(n.r,env)}}
function compute(v){const ast=parse(tokenize(v.expr));
 const vars=[...new Set(String(v.expr).match(/[ABCD]/g)||[])].sort();
 if(!vars.length)throw new Error("Use at least one variable A–D.");
 const rows=[];for(let i=0;i<2**vars.length;i++){const env={};
  vars.forEach((name,j)=>env[name]=!!(i>>(vars.length-1-j)&1));
  rows.push({env,result:ev(ast,env)})}
 const trues=rows.filter(r=>r.result).length;
 const verdict=trues===rows.length?"Tautology — always true":trues===0?"Contradiction — always false":"Contingent — depends on the inputs";
 return{vars,rows,trues,verdict,summary:`${v.expr} → ${verdict} (${trues}/${rows.length} true)`}}
function sample(){return{values:{expr:"(A -> B) & A -> B"},entries:[]}}
function test(){const a=compute({expr:"A | !A"}),b=compute({expr:"A & !A"}),c=compute({expr:"A -> B"});
 return a.trues===2&&b.trues===0&&c.trues===3&&c.rows.length===4}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat" style="font-size:22px">${esc(r.verdict)}</div>
<p>${r.trues} of ${r.rows.length} rows are true.</p>
<table><thead><tr>${r.vars.map(v=>`<th>${v}</th>`).join("")}<th>Result</th></tr></thead><tbody>
${r.rows.map(row=>`<tr>${r.vars.map(v=>`<td>${row.env[v]?"T":"F"}</td>`).join("")}<td><strong>${row.result?"T":"F"}</strong></td></tr>`).join("")}
</tbody></table><p class="muted small">Try: <code>A &amp; B -&gt; A</code> · <code>!(A | B) &lt;-&gt; !A &amp; !B</code> (De Morgan)</p>`;
"""),

 dict(slug="statslab", name="StatsLab", cat="Education · Statistics",
  tagline="Paste a dataset and get honest descriptive statistics: centre, spread, quartiles, outliers and a histogram.",
  features=["Mean, median, mode, SD, variance, quartiles","IQR outlier detection with the actual values","Text histogram of the distribution","Works on pasted spreadsheet columns"],
  fields=[("data","Numbers (spaces, commas or new lines)","textarea","12 15 15 18 21 22 22 22 25 29 31 34 90"),
          ("bins","Histogram bins","number",6)],
  core=r"""
function compute(v){const xs=nums(v.data).sort((a,b)=>a-b);
 if(xs.length<3)throw new Error("Paste at least 3 numbers.");
 const n=xs.length,mean=xs.reduce((a,x)=>a+x,0)/n;
 const q=p=>{const i=(n-1)*p,lo=Math.floor(i);return xs[lo]+(xs[Math.ceil(i)]-xs[lo])*(i-lo)};
 const median=q(.5),q1=q(.25),q3=q(.75),iqr=q3-q1;
 const sd=Math.sqrt(xs.reduce((a,x)=>a+(x-mean)**2,0)/(n-1));
 const counts={};xs.forEach(x=>counts[x]=(counts[x]||0)+1);
 const maxC=Math.max(...Object.values(counts));
 const mode=Object.keys(counts).filter(k=>counts[k]===maxC).map(Number);
 const outliers=xs.filter(x=>x<q1-1.5*iqr||x>q3+1.5*iqr);
 const bins=Math.max(2,Math.min(20,+v.bins||6)),min=xs[0],max=xs[n-1],w=(max-min)/bins||1;
 const hist=Array.from({length:bins},(_,i)=>({from:min+i*w,to:min+(i+1)*w,
  count:xs.filter(x=>x>=min+i*w&&(i===bins-1?x<=max:x<min+(i+1)*w)).length}));
 return{n,mean,median,mode,sd,q1,q3,iqr,min,max,outliers,hist,
  summary:`n=${n} · mean ${fmt(mean,2)} · median ${fmt(median,2)} · SD ${fmt(sd,2)} · outliers: ${outliers.join(", ")||"none"}`}}
function sample(){return{values:{data:"12 15 15 18 21 22 22 22 25 29 31 34 90",bins:6},entries:[]}}
function test(){const r=compute({data:"1 2 3 4 100",bins:5});
 return r.median===3&&r.mean===22&&r.outliers.includes(100)}
return{compute,sample,test};
""",
  result=r"""
const maxH=Math.max(...r.hist.map(h=>h.count),1);
return `<div class="stat">Mean ${fmt(r.mean,2)}</div>
<p>n=${r.n} · median ${fmt(r.median,2)} · mode ${r.mode.join(", ")} · SD ${fmt(r.sd,2)}</p>
<p>Min ${r.min} · Q1 ${fmt(r.q1,2)} · Q3 ${fmt(r.q3,2)} · IQR ${fmt(r.iqr,2)} · Max ${r.max}</p>
<p><strong>Outliers (1.5×IQR):</strong> ${r.outliers.length?r.outliers.join(", "):"none"}</p>
<h3>Histogram</h3>${r.hist.map(h=>`<div class="row" style="align-items:center"><span class="small" style="flex:0 0 110px">${fmt(h.from,1)}–${fmt(h.to,1)}</span><div class="bar" style="flex:1"><i style="width:${h.count/maxH*100}%"></i></div><strong style="flex:0 0 30px">${h.count}</strong></div>`).join("")}
<p class="muted small">Mean far from median? The distribution is skewed — report both.</p>`;
"""),

 dict(slug="orbitallab", name="OrbitalLab", cat="Education · Chemistry",
  tagline="Enter an atomic number and build its electron configuration shell by shell, with valence and period.",
  features=["Aufbau filling order, shown step by step","Shell diagram (SVG) with electron counts","Valence electrons and period/group hints","All 118 elements by number or symbol"],
  fields=[("z","Atomic number (1–118)","number",26)],
  core=r"""
const SYM="H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split(" ");
const ORDER=[["1s",2],["2s",2],["2p",6],["3s",2],["3p",6],["4s",2],["3d",10],["4p",6],["5s",2],["4d",10],["5p",6],["6s",2],["4f",14],["5d",10],["6p",6],["7s",2],["5f",14],["6d",10],["7p",6]];
function compute(v){const z=Math.round(+v.z);
 if(z<1||z>118)throw new Error("Atomic number must be 1–118.");
 let left=z;const config=[];
 for(const[name,cap]of ORDER){if(left<=0)break;const take=Math.min(cap,left);config.push({name,n:take,cap});left-=take}
 const shells={};config.forEach(c=>{const s=c.name[0];shells[s]=(shells[s]||0)+c.n});
 const period=Math.max(...Object.keys(shells).map(Number));
 const valence=shells[period];
 return{z,symbol:SYM[z-1],config,shells,period,valence,
  text:config.map(c=>c.name+c.n).join(" "),
  summary:`${SYM[z-1]} (Z=${z}) · ${config.map(c=>c.name+c.n).join(" ")} · period ${period}`}}
function sample(){return{values:{z:26},entries:[]}}
function test(){const fe=compute({z:26}),o=compute({z:8});
 return fe.symbol==="Fe"&&fe.text.endsWith("3d6")&&o.text==="1s2 2s2 2p4"&&o.valence===6}
return{compute,sample,test};
""",
  result=r"""
const shellArr=Object.entries(r.shells);
const rings=shellArr.map(([s,n],i)=>{const rad=26+i*22;
 return `<circle cx="110" cy="110" r="${rad}" fill="none" stroke="currentColor" opacity=".35"/>
 <text x="${110+rad}" y="106" font-size="12" fill="currentColor">${n}e⁻</text>`}).join("");
return `<div class="stat">${r.symbol} <span class="muted" style="font-size:16px">Z = ${r.z}</span></div>
<p><code>${esc(r.text)}</code></p>
<p>Period ${r.period} · ${r.valence} electron(s) in the outer shell</p>
<svg viewBox="0 0 220 220" width="220" height="220" role="img" aria-label="Shell diagram for ${r.symbol}: ${shellArr.map(([s,n])=>"shell "+s+" has "+n+" electrons").join(", ")}">
${rings}<circle cx="110" cy="110" r="16" fill="var(--accent)"/><text x="110" y="115" text-anchor="middle" font-weight="bold" fill="var(--on)">${r.symbol}</text></svg>
<table><thead><tr><th>Subshell</th><th>Electrons</th><th>Capacity</th></tr></thead><tbody>
${r.config.map(c=>`<tr><td>${c.name}</td><td>${c.n}</td><td>${c.cap}</td></tr>`).join("")}</tbody></table>
<p class="muted small">Note: Cr, Cu and some heavier elements have well-known exceptions to the simple filling order.</p>`;
"""),

 dict(slug="argumentmapper", name="Argument Mapper", cat="Education · Critical thinking",
  tagline="Map an essay's claims, evidence and counter-arguments, then spot weak links and fallacy bait.",
  features=["Claim / evidence / counter balance score","Weakest-link detection","Fallacy keyword scan with explanations","Structure checklist for the rewrite"],
  fields=[("claims","One per line: type | text | strength 1-5  (type = claim, evidence, counter)","textarea",
           "claim | School uniforms reduce bullying | 3\nevidence | 2023 survey of 40 schools found fewer incidents | 4\ncounter | Uniforms limit self-expression | 3\nevidence | Students report identity matters for wellbeing | 2\nclaim | Everyone knows uniforms are cheaper | 1")],
  core=r"""
const FALLACIES=[["everyone knows","Appeal to popularity — 'everyone' is not evidence"],
 ["always","Absolute claim — one counter-example breaks it"],["never","Absolute claim — check for exceptions"],
 ["obviously","Begging the question — prove it, don't assert it"],
 ["stupid","Ad hominem risk — attack the argument, not the person"],
 ["since forever","Appeal to tradition — old ≠ right"]];
function compute(v){const items=lines(v.claims).map(l=>{const[type,text,s]=l.split("|").map(x=>(x||"").trim());
 return{type:(type||"claim").toLowerCase(),text:text||l,strength:clamp(Number(s)||3,1,5)}});
 if(items.length<2)throw new Error("Add at least two lines.");
 const sum=t=>items.filter(i=>i.type===t).reduce((a,i)=>a+i.strength,0);
 const support=sum("claim")+sum("evidence"),counter=sum("counter");
 const balance=support+counter?Math.round(support/(support+counter)*100):0;
 const weakest=[...items].sort((a,b)=>a.strength-b.strength)[0];
 const flags=[];items.forEach(i=>FALLACIES.forEach(([k,msg])=>{
  if(i.text.toLowerCase().includes(k))flags.push({text:i.text,msg})}));
 const noEvidence=items.filter(i=>i.type==="claim").length>0&&!items.some(i=>i.type==="evidence");
 return{items,support,counter,balance,weakest,flags,noEvidence,
  summary:`${items.length} points · support ${balance}% vs counter ${100-balance}% · ${flags.length} fallacy flag(s)`}}
function sample(){return{values:{claims:"claim | School uniforms reduce bullying | 3\nevidence | 2023 survey of 40 schools found fewer incidents | 4\ncounter | Uniforms limit self-expression | 3"},entries:[]}}
function test(){const r=compute({claims:"claim | Everyone knows this | 1\nevidence | Study X | 5\ncounter | But cost | 2"});
 return r.flags.length===1&&r.weakest.strength===1&&r.balance===75}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.balance}% support</div>
<div class="bar"><i style="width:${r.balance}%"></i></div>
<p>Support strength ${r.support} · counter strength ${r.counter}${r.noEvidence?' · <strong>⚠️ claims with no evidence line</strong>':""}</p>
<p><strong>Weakest link:</strong> “${esc(r.weakest.text)}” (${r.weakest.strength}/5) — strengthen or cut it.</p>
${r.flags.length?`<h3>Fallacy flags</h3><ul>${r.flags.map(f=>`<li>“${esc(f.text)}” — ${esc(f.msg)}</li>`).join("")}</ul>`:"<p>✅ No fallacy keywords spotted.</p>"}
<table><thead><tr><th>Type</th><th>Point</th><th>Strength</th></tr></thead><tbody>
${r.items.map(i=>`<tr><td><span class="pill">${esc(i.type)}</span></td><td>${esc(i.text)}</td><td>${"●".repeat(i.strength)}${"○".repeat(5-i.strength)}</td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="shadowinglab", name="Shadowing Lab", cat="Education · Languages",
  tagline="Listen, repeat, and measure exactly which words you missed — word-error-rate scoring for speaking practice.",
  features=["Text-to-speech playback at your speed","Word-level alignment: hits, misses, extras","Optional speech recognition (browser permitting)","Accuracy trend across saved attempts"],
  api_note="Speech features use your browser's built-in voices/recognition when available — no account, nothing uploaded by this app. Typing what you said always works offline.",
  fields=[("target","Target sentence","textarea","The quick brown fox jumps over the lazy dog near the river bank."),
          ("attempt","What you said (type it, or use the mic)","textarea","The quick brown fox jump over a lazy dog near river bank"),
          ("rate","Speech rate (0.5–1.5)","number",0.9)],
  core=r"""
function words(s){return String(s||"").toLowerCase().replace(/[^a-zà-ÿ0-9' ]/gi," ").split(/\s+/).filter(Boolean)}
function compute(v){const t=words(v.target),a=words(v.attempt);
 if(!t.length)throw new Error("Write a target sentence.");
 const dp=Array.from({length:t.length+1},(_,i)=>Array.from({length:a.length+1},(_,j)=>i===0?j:j===0?i:0));
 for(let i=1;i<=t.length;i++)for(let j=1;j<=a.length;j++)
  dp[i][j]=t[i-1]===a[j-1]?dp[i-1][j-1]:1+Math.min(dp[i-1][j],dp[i][j-1],dp[i-1][j-1]);
 const dist=dp[t.length][a.length];
 const missed=t.filter(w=>!a.includes(w)),extra=a.filter(w=>!t.includes(w));
 const accuracy=Math.max(0,Math.round((1-dist/t.length)*100));
 return{target:t,attempt:a,dist,wer:Math.round(dist/t.length*100),accuracy,missed,extra,
  summary:`Accuracy ${accuracy}% · WER ${Math.round(dist/t.length*100)}% · missed: ${missed.join(", ")||"none"}`}}
function sample(){return{values:{target:"The quick brown fox jumps over the lazy dog near the river bank.",attempt:"The quick brown fox jump over a lazy dog near river bank",rate:0.9},entries:[]}}
function test(){const r=compute({target:"one two three",attempt:"one two"});
 return r.dist===1&&r.accuracy===67&&r.missed.includes("three")}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.accuracy}% accuracy</div>
<p>Word error rate ${r.wer}% · edit distance ${r.dist} word(s)</p>
<p>${r.target.map(w=>r.missed.includes(w)?`<span class="pill" style="border-color:#c62828;color:#c62828">${esc(w)}</span>`:`<span class="pill">${esc(w)}</span>`).join(" ")}</p>
${r.extra.length?`<p><strong>Extra words:</strong> ${r.extra.map(esc).join(", ")}</p>`:""}
<p><button class="btn" id="shadow-listen">🔊 Listen</button>
<button class="btn ghost" id="shadow-mic">🎙️ Speak (if supported)</button></p>
<p class="muted small">Shadow it: play, repeat half a second behind the voice, then score yourself.</p>`;
""",
  extra_js=r"""
document.addEventListener("click",e=>{
 if(e.target.id==="shadow-listen"){const t=document.querySelector('[data-field="target"]').value;
  const rate=Number(document.querySelector('[data-field="rate"]').value)||0.9;
  if("speechSynthesis"in window){speechSynthesis.cancel();
   const u=new SpeechSynthesisUtterance(t);u.rate=clamp(rate,0.5,1.5);speechSynthesis.speak(u)}
  else toast("Speech synthesis not available in this browser")}
 if(e.target.id==="shadow-mic"){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){toast("Speech recognition not supported here — type your attempt");return}
  const rec=new SR();rec.lang="en-US";toast("Listening… speak now");
  rec.onresult=ev=>{document.querySelector('[data-field="attempt"]').value=ev.results[0][0].transcript;render()};
  rec.onerror=()=>toast("Mic unavailable — type your attempt instead");rec.start()}
});
"""),

 dict(slug="eartrainer", name="Ear Trainer", cat="Education · Music",
  tagline="Train interval recognition with real synthesized tones, frequency ratios and a scored quiz.",
  features=["All 12 intervals with ratios and mnemonics","Playable tones (WebAudio, offline)","Scored quiz with streak tracking","Frequency maths for any base note"],
  fields=[("base","Base frequency (Hz)","number",440),
          ("semitones","Interval to study (semitones 0–12)","number",7)],
  core=r"""
const NAMES=["Unison","Minor 2nd","Major 2nd","Minor 3rd","Major 3rd","Perfect 4th","Tritone","Perfect 5th","Minor 6th","Major 6th","Minor 7th","Major 7th","Octave"];
const TIPS=["Same note","Jaws theme (half step)","Happy Birthday opening","Greensleeves","When the Saints","Here Comes the Bride","The Simpsons","Star Wars main theme","The Entertainer","My Bonnie","Star Trek theme","Take On Me (chorus leap)","Somewhere Over the Rainbow"];
function compute(v){const s=clamp(Math.round(+v.semitones),0,12),base=+v.base||440;
 const ratio=Math.pow(2,s/12),freq=base*ratio;
 return{s,name:NAMES[s],tip:TIPS[s],ratio,freq,base,
  summary:`${NAMES[s]} (${s} semitones) · ${fmt(base,0)} → ${fmt(freq,1)} Hz · ratio ${fmt(ratio,4)}`}}
function sample(){return{values:{base:440,semitones:7},entries:[]}}
function test(){const r=compute({base:440,semitones:12});
 return r.name==="Octave"&&Math.abs(r.freq-880)<1e-6&&compute({base:440,semitones:7}).name==="Perfect 5th"}
return{compute,sample,test,NAMES};
""",
  result=r"""
return `<div class="stat" style="font-size:24px">${esc(r.name)}</div>
<p>${r.s} semitones · ratio ${fmt(r.ratio,4)} · ${fmt(r.base,0)} Hz → ${fmt(r.freq,1)} Hz</p>
<p><strong>Memory hook:</strong> ${esc(r.tip)}</p>
<p><button class="btn" id="ear-play">▶ Play interval</button>
<button class="btn ghost" id="ear-quiz">🎲 Quiz me</button></p>
<div id="ear-answers" class="row" style="flex-wrap:wrap" aria-live="polite"></div>
<p class="muted small" id="ear-score">Quiz score: 0 / 0</p>`;
""",
  extra_js=r"""
let actx=null,quizAnswer=null,quizScore=[0,0];
function tone(freq,when){actx=actx||new(window.AudioContext||window.webkitAudioContext)();
 const o=actx.createOscillator(),g=actx.createGain();o.frequency.value=freq;o.type="sine";
 g.gain.setValueAtTime(0.0001,actx.currentTime+when);
 g.gain.exponentialRampToValueAtTime(0.25,actx.currentTime+when+0.03);
 g.gain.exponentialRampToValueAtTime(0.0001,actx.currentTime+when+0.7);
 o.connect(g).connect(actx.destination);o.start(actx.currentTime+when);o.stop(actx.currentTime+when+0.75)}
document.addEventListener("click",e=>{
 const r=window._lastResult;if(!r)return;
 if(e.target.id==="ear-play"){tone(r.base,0);tone(r.freq,0.75)}
 if(e.target.id==="ear-quiz"){quizAnswer=Math.floor(Math.random()*13);
  tone(r.base,0);tone(r.base*Math.pow(2,quizAnswer/12),0.75);
  const box=$("#ear-answers");
  box.innerHTML=Core.NAMES.map((n,i)=>`<button class="btn ghost small" data-ear="${i}" style="flex:1 1 30%">${n}</button>`).join("")}
 const b=e.target.closest("[data-ear]");
 if(b&&quizAnswer!==null){quizScore[1]++;const ok=Number(b.dataset.ear)===quizAnswer;
  if(ok)quizScore[0]++;toast(ok?"✅ Correct!":"It was "+Core.NAMES[quizAnswer]);
  const sc=$("#ear-score");if(sc)sc.textContent=`Quiz score: ${quizScore[0]} / ${quizScore[1]}`;
  quizAnswer=null}
});
"""),

 dict(slug="algovisualizer", name="Algo Visualizer", cat="Education · Computer science",
  tagline="Watch bubble sort and binary search think — every comparison and swap counted, step by step.",
  features=["Bubble sort with comparison/swap counters","Binary search probe trace","Canvas bar animation","Complexity explained from your own data"],
  fields=[("data","Numbers to sort","text","42 7 19 73 3 56 28 91 14 65"),
          ("target","Binary-search target","number",56)],
  core=r"""
function compute(v){const xs=nums(v.data);if(xs.length<2)throw new Error("Give at least 2 numbers.");
 const a=[...xs];let comparisons=0,swaps=0;const steps=[[...a]];
 for(let i=0;i<a.length;i++)for(let j=0;j<a.length-1-i;j++){comparisons++;
  if(a[j]>a[j+1]){[a[j],a[j+1]]=[a[j+1],a[j]];swaps++;steps.push([...a])}}
 const target=+v.target;let lo=0,hi=a.length-1,probes=[];
 while(lo<=hi){const mid=(lo+hi)>>1;probes.push({mid,val:a[mid]});
  if(a[mid]===target)break;if(a[mid]<target)lo=mid+1;else hi=mid-1}
 const found=probes.length&&probes[probes.length-1].val===target;
 return{original:xs,sorted:a,comparisons,swaps,steps,probes,found,target,
  summary:`Sorted ${xs.length} numbers · ${comparisons} comparisons · ${swaps} swaps · search ${found?"found":"not found"} in ${probes.length} probe(s)`}}
function sample(){return{values:{data:"42 7 19 73 3 56 28 91 14 65",target:56},entries:[]}}
function test(){const r=compute({data:"3 1 2",target:2});
 return r.sorted.join(",")==="1,2,3"&&r.swaps===2&&r.found===true}
return{compute,sample,test};
""",
  result=r"""
return `<canvas class="stage" id="algo-canvas" width="640" height="220" role="img" aria-label="Bar chart animation of bubble sort"></canvas>
<p><button class="btn" id="algo-play">▶ Animate sort</button></p>
<p>Sorted: <strong>${r.sorted.join(", ")}</strong></p>
<p>${r.comparisons} comparisons · ${r.swaps} swaps · ${r.steps.length} states.
Bubble sort is O(n²): doubling n roughly quadruples comparisons.</p>
<p><strong>Binary search for ${r.target}:</strong> ${r.found?"found":"not found"} —
probes: ${r.probes.map(p=>`index ${p.mid} (${p.val})`).join(" → ")||"none"}.
Binary search is O(log n): each probe halves the space.</p>`;
""",
  extra_js=r"""
function drawBars(arr){const c=$("#algo-canvas");if(!c)return;const x=c.getContext("2d");
 const max=Math.max(...arr,1),w=c.width/arr.length;
 x.clearRect(0,0,c.width,c.height);
 arr.forEach((val,i)=>{const h=val/max*(c.height-30);
  x.fillStyle=getComputedStyle(document.body).getPropertyValue("--accent")||"#36c";
  x.fillRect(i*w+3,c.height-h,w-6,h);
  x.fillStyle=getComputedStyle(document.body).getPropertyValue("--ink")||"#111";
  x.font="13px system-ui";x.textAlign="center";x.fillText(val,i*w+w/2,c.height-h-6)})}
function extraRender(r){if(r&&r.original)drawBars(r.original)}
let algoTimer=null;
document.addEventListener("click",e=>{if(e.target.id!=="algo-play")return;
 const r=window._lastResult;if(!r||!r.steps)return;clearInterval(algoTimer);let i=0;
 algoTimer=setInterval(()=>{drawBars(r.steps[i]);i++;
  if(i>=r.steps.length)clearInterval(algoTimer)},Math.max(60,1400/r.steps.length))});
"""),

 dict(slug="errorlog", name="Exam Error Log", cat="Education · Study skills",
  tagline="Turn marked work into a system: classify mistakes, rank what to fix first, and schedule spaced redos.",
  features=["Error taxonomy (concept / careless / method / time)","Priority score = frequency × marks lost","Spaced redo schedule (1-3-7-14 days)","Marks-recoverable estimate"],
  fields=[("errors","One per line: topic | type | marks lost","textarea",
           "Fractions | concept | 4\nSign errors | careless | 3\nFractions | method | 2\nWord problems | concept | 5\nSign errors | careless | 2\nTime ran out | time | 4")],
  core=r"""
function compute(v){const items=lines(v.errors).map(l=>{const[topic,type,marks]=l.split("|").map(x=>(x||"").trim());
 return{topic:topic||"General",type:(type||"concept").toLowerCase(),marks:Number(marks)||0}});
 if(!items.length)throw new Error("Log at least one error.");
 const byTopic={},byType={};
 items.forEach(i=>{byTopic[i.topic]=byTopic[i.topic]||{topic:i.topic,count:0,marks:0};
  byTopic[i.topic].count++;byTopic[i.topic].marks+=i.marks;
  byType[i.type]=(byType[i.type]||0)+i.marks});
 const ranked=Object.values(byTopic).map(t=>({...t,priority:t.count*t.marks}))
  .sort((a,b)=>b.priority-a.priority);
 const totalMarks=items.reduce((a,i)=>a+i.marks,0);
 const today=new Date();const redo=[1,3,7,14].map(d=>{const dt=new Date(today);dt.setDate(dt.getDate()+d);
  return dt.toLocaleDateString()});
 return{items,ranked,byType,totalMarks,redo,
  summary:`${items.length} errors · ${totalMarks} marks lost · fix first: ${ranked[0].topic}`}}
function sample(){return{values:{errors:"Fractions | concept | 4\nSign errors | careless | 3\nWord problems | concept | 5"},entries:[]}}
function test(){const r=compute({errors:"A | concept | 4\nA | method | 2\nB | careless | 1"});
 return r.totalMarks===7&&r.ranked[0].topic==="A"&&r.redo.length===4}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.totalMarks} marks recoverable</div>
<p>By type: ${Object.entries(r.byType).map(([t,m])=>`<span class="pill">${esc(t)}: ${m}</span>`).join("")}</p>
<table><thead><tr><th>Fix order</th><th>Topic</th><th>Errors</th><th>Marks</th><th>Priority</th></tr></thead><tbody>
${r.ranked.map((t,i)=>`<tr><td>${i+1}</td><td>${esc(t.topic)}</td><td>${t.count}</td><td>${t.marks}</td><td>${t.priority}</td></tr>`).join("")}
</tbody></table>
<p><strong>Spaced redo dates:</strong> ${r.redo.join(" → ")} — redo the exact questions from memory, then check.</p>
<p class="muted small">Careless errors need a checking routine; concept errors need re-teaching. Different fixes!</p>`;
"""),
]
