#!/usr/bin/env python3
"""Wave 5 — Health & wellbeing (non-diagnostic). Original code, MIT."""

APPS = [
 dict(slug="breathpace", name="BreathPace", cat="Health · Breathing",
  tagline="Guided breathing patterns with exact phase timing — box, 4-7-8, coherent breathing or your own rhythm.",
  features=["Phase-by-phase schedule (inhale / hold / exhale / hold)","Breaths-per-minute and total session time","Animated pacer you can follow with sound cues","Session snapshots saved locally"],
  disclaimer="Wellbeing tool only — not a medical device and not a diagnosis or treatment. Stop if you feel dizzy.",
  fields=[("inhale","Inhale (seconds)","number",4),("hold1","Hold after inhale (s)","number",4),
          ("exhale","Exhale (seconds)","number",4),("hold2","Hold after exhale (s)","number",4),
          ("cycles","Cycles","number",10)],
  core=r"""
function compute(v){const p=[["Inhale",+v.inhale],["Hold",+v.hold1],["Exhale",+v.exhale],["Hold",+v.hold2]].filter(x=>x[1]>0);
 if(!p.length||+v.cycles<1)throw new Error("Set at least one phase and 1 cycle.");
 const cycle=p.reduce((a,x)=>a+x[1],0),total=cycle*v.cycles,bpm=60/cycle;
 const schedule=[];let t=0;for(let c=0;c<v.cycles;c++)for(const[name,d]of p){schedule.push({cycle:c+1,name,start:t,dur:d});t+=d}
 return{cycle,total,bpm,schedule,summary:`${v.cycles} cycles · ${fmt(bpm,1)} breaths/min · ${fmt(total/60,1)} min`}}
function sample(){return{values:{inhale:4,hold1:4,exhale:4,hold2:4,cycles:10},
 entries:[{id:"s1",date:"Sample",values:{inhale:4,hold1:0,exhale:6,hold2:0,cycles:12},summary:"12 cycles · 6 breaths/min · 2 min"}]}}
function test(){const r=compute({inhale:4,hold1:4,exhale:4,hold2:4,cycles:10});
 return r.cycle===16&&r.total===160&&Math.abs(r.bpm-3.75)<1e-9&&r.schedule.length===40}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${fmt(r.bpm,1)} breaths/min</div>
<p>${fmt(r.total/60,1)} minutes total · ${r.cycle}s per cycle</p>
<div class="bar" role="img" aria-label="Session progress bar"><i id="pace-bar" style="width:0%"></i></div>
<p id="pace-now" class="muted" aria-live="polite">Press start and follow the phases.</p>
<p><button class="btn" id="pace-start">Start pacer</button> <button class="btn ghost" id="pace-stop">Stop</button></p>
<table><thead><tr><th>Cycle</th><th>Phase</th><th>Starts</th><th>Length</th></tr></thead><tbody>
${r.schedule.slice(0,16).map(s=>`<tr><td>${s.cycle}</td><td>${s.name}</td><td>${s.start}s</td><td>${s.dur}s</td></tr>`).join("")}
</tbody></table>${r.schedule.length>16?`<p class="muted small">…and ${r.schedule.length-16} more phases.</p>`:""}`;
""",
  extra_js=r"""
let paceTimer=null;
document.addEventListener("click",e=>{
 if(e.target.id==="pace-stop"){clearInterval(paceTimer);paceTimer=null;const n=$("#pace-now");if(n)n.textContent="Stopped."}
 if(e.target.id==="pace-start"){const r=window._lastResult;if(!r||!r.schedule)return;
  clearInterval(paceTimer);const t0=Date.now();
  const tick=()=>{const el=(Date.now()-t0)/1000;const cur=r.schedule.find(s=>el>=s.start&&el<s.start+s.dur);
   const n=$("#pace-now"),b=$("#pace-bar");if(!n)return;
   if(!cur){n.textContent="Session complete ✓";clearInterval(paceTimer);return}
   n.textContent=`Cycle ${cur.cycle} — ${cur.name} (${Math.ceil(cur.start+cur.dur-el)}s)`;
   if(b)b.style.width=Math.min(100,el/r.total*100)+"%"};
  tick();paceTimer=setInterval(tick,200)}
});
"""),

 dict(slug="posturebreak", name="PostureBreak", cat="Health · Ergonomics",
  tagline="Turn a long desk day into a realistic break schedule with posture resets and movement snacks.",
  features=["Break timetable from your start time","Movement minutes vs sitting minutes","Rotating posture-reset suggestions","Printable schedule"],
  disclaimer="General ergonomics guidance, not medical advice. Persistent pain deserves a professional assessment.",
  fields=[("start","Work starts at","time","09:00"),("hours","Work hours","number",8),
          ("every","Break every (minutes)","number",50),("len","Break length (minutes)","number",5)],
  core=r"""
const MOVES=["Stand, roll shoulders back 10×","Walk to get water","Neck half-circles, slow","Hip flexor stretch, both sides","Look far away + blink slowly","Calf raises ×15","Open chest in a doorway","March on the spot 30s"];
function compute(v){const[h,m]=String(v.start).split(":").map(Number);const startMin=(h||9)*60+(m||0);
 const total=+v.hours*60,every=+v.every,len=+v.len;
 if(total<=0||every<=0||len<=0||len>=every)throw new Error("Check hours and break settings (break must be shorter than the interval).");
 const breaks=[];let t=every,i=0;
 while(t<total){breaks.push({at:startMin+t,move:MOVES[i%MOVES.length],len});t+=every;i++}
 const moveMin=breaks.length*len,sitMin=total-moveMin;
 const clock=x=>String(Math.floor(x/60)%24).padStart(2,"0")+":"+String(x%60).padStart(2,"0");
 return{breaks:breaks.map(b=>({...b,time:clock(b.at)})),moveMin,sitMin,ratio:moveMin/total*100,
  summary:`${breaks.length} breaks · ${moveMin} min moving · ${fmt(moveMin/total*100,1)}% of the day`}}
function sample(){return{values:{start:"09:00",hours:8,every:50,len:5},entries:[]}}
function test(){const r=compute({start:"09:00",hours:8,every:50,len:5});
 return r.breaks.length===9&&r.moveMin===45&&r.breaks[0].time==="09:50"}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.breaks.length} breaks</div>
<p>${r.moveMin} min moving · ${r.sitMin} min sitting · ${fmt(r.ratio,1)}% movement</p>
<div class="bar"><i style="width:${clamp(r.ratio,0,100)}%"></i></div>
<table><thead><tr><th>Time</th><th>Reset</th><th>Length</th></tr></thead><tbody>
${r.breaks.map(b=>`<tr><td>${b.time}</td><td>${esc(b.move)}</td><td>${b.len} min</td></tr>`).join("")}
</tbody></table><p><button class="btn ghost" onclick="window.print()">Print schedule</button></p>`;
"""),

 dict(slug="eyerest", name="EyeRest 20-20-20", cat="Health · Eyes",
  tagline="The 20-20-20 rule made practical: plan screen breaks, distance targets and blink resets for your day.",
  features=["Break count for your screen day","20-second countdown timer","Distance and lighting checklist","Strain self-check log (not a diagnosis)"],
  disclaimer="Comfort tool only. Eye pain, vision changes or headaches need an eye professional, not an app.",
  fields=[("hours","Screen hours today","number",7),("interval","Break every (minutes)","number",20),
          ("dryness","Eye dryness now (1–5)","range",2,["1","5","1"]),("headache","Head/neck tension (1–5)","range",2,["1","5","1"])],
  core=r"""
function compute(v){const mins=+v.hours*60,iv=+v.interval;
 if(mins<=0||iv<=0)throw new Error("Enter screen hours and an interval.");
 const breaks=Math.floor(mins/iv),restSec=breaks*20,strain=(+v.dryness+ +v.headache)/2;
 const level=strain<=2?"Comfortable":strain<=3.5?"Mild strain — keep the breaks":"High strain — shorten sessions and consider professional advice";
 return{breaks,restSec,strain,level,summary:`${breaks} eye breaks · ${fmt(restSec/60,1)} min looking far · strain ${fmt(strain,1)}/5`}}
function sample(){return{values:{hours:7,interval:20,dryness:2,headache:2},entries:[]}}
function test(){const r=compute({hours:7,interval:20,dryness:4,headache:4});
 return r.breaks===21&&r.restSec===420&&r.strain===4}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.breaks} breaks</div>
<p>Every break: look at something ~6 m (20 ft) away for 20 seconds. Total far-focus time: ${fmt(r.restSec/60,1)} min.</p>
<p><span class="pill">Strain self-check ${fmt(r.strain,1)}/5</span> ${esc(r.level)}</p>
<p class="stat" id="eye-count" aria-live="polite">20</p>
<p><button class="btn" id="eye-start">Start 20s far-focus</button></p>
<ul><li>Screen at arm's length, top at eye level</li><li>Match screen brightness to the room</li>
<li>Blink fully a few times each break</li><li>Increase text size before leaning in</li></ul>`;
""",
  extra_js=r"""
let eyeTimer=null;
document.addEventListener("click",e=>{if(e.target.id!=="eye-start")return;
 clearInterval(eyeTimer);let n=20;const el=$("#eye-count");
 eyeTimer=setInterval(()=>{n--;if(el)el.textContent=Math.max(0,n);
  if(n<=0){clearInterval(eyeTimer);toast("Done — back to work ✓")}},1000)});
"""),

 dict(slug="circadianlight", name="Circadian Light", cat="Health · Sleep rhythm",
  tagline="Plan daylight, dimming, caffeine cutoff and wind-down around your wake and sleep times.",
  features=["Morning light window from wake time","Evening dim + wind-down anchors","Caffeine cutoff estimate","Sleep-duration check against your target"],
  disclaimer="Lifestyle planning aid based on general sleep-hygiene guidance — not a diagnosis or treatment for sleep disorders.",
  fields=[("wake","Wake time","time","07:00"),("sleep","Lights-out time","time","23:00"),
          ("target","Target sleep (hours)","number",8),("caffeine","Caffeine sensitivity (hours before bed)","number",8)],
  core=r"""
function mins(t){const[h,m]=String(t).split(":").map(Number);return(h||0)*60+(m||0)}
function clock(x){x=((x%1440)+1440)%1440;return String(Math.floor(x/60)).padStart(2,"0")+":"+String(x%60).padStart(2,"0")}
function compute(v){const wake=mins(v.wake),sleep=mins(v.sleep);
 let dur=sleep-wake;if(dur<=0)dur+=1440;const sleepH=(1440-dur)/60;
 const plan=[["Bright daylight / walk outside",wake,wake+60],["Last caffeine",sleep-+v.caffeine*60,null],
  ["Dim lights, screens warmer",sleep-120,null],["Wind-down (shower, book, prep tomorrow)",sleep-60,null],
  ["Lights out",sleep,null],["Wake",wake,null]];
 return{sleepH,target:+v.target,gap:sleepH-+v.target,
  plan:plan.map(p=>({label:p[0],from:clock(p[1]),to:p[2]===null?"":clock(p[2])})),
  summary:`${fmt(sleepH,1)}h sleep window · target ${v.target}h · gap ${fmt(sleepH-+v.target,1)}h`}}
function sample(){return{values:{wake:"07:00",sleep:"23:00",target:8,caffeine:8},entries:[]}}
function test(){const r=compute({wake:"07:00",sleep:"23:00",target:8,caffeine:8});
 return r.sleepH===8&&r.gap===0&&r.plan[1].from==="15:00"&&r.plan[0].to==="08:00"}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${fmt(r.sleepH,1)}h sleep window</div>
<p>${r.gap>=0?"✅ Meets":"⚠️ Short of"} your ${r.target}h target by ${fmt(Math.abs(r.gap),1)}h.</p>
<table><thead><tr><th>Anchor</th><th>When</th></tr></thead><tbody>
${r.plan.map(p=>`<tr><td>${esc(p.label)}</td><td>${p.from}${p.to?" – "+p.to:""}</td></tr>`).join("")}
</tbody></table><p class="muted small">Consistency matters more than perfection: keep wake time steady, even on weekends.</p>`;
"""),

 dict(slug="strengthprogression", name="Strength Progression", cat="Health · Training",
  tagline="Estimate your one-rep max, get exact percentage loads and a sensible next-session target with plate maths.",
  features=["Epley + Brzycki 1RM estimates side by side","Percentage load table (50–95%)","Next-session progression with plate rounding","Warm-up ramp generator"],
  disclaimer="Training calculator, not coaching or medical advice. Use loads you can lift with good form; stop if something hurts.",
  fields=[("weight","Weight lifted (kg)","number",80),("reps","Reps completed","number",5),
          ("bar","Bar weight (kg)","number",20),("increment","Progression step (%)","number",2.5)],
  core=r"""
function compute(v){const w=+v.weight,reps=+v.reps,bar=+v.bar;
 if(w<=0||reps<1||reps>30)throw new Error("Enter a weight and 1–30 reps.");
 const epley=w*(1+reps/30),brzycki=reps<37?w*36/(37-reps):epley,oneRM=(epley+brzycki)/2;
 const table=[50,60,70,75,80,85,90,95].map(p=>({pct:p,load:Math.round(oneRM*p/100*2)/2}));
 const rawNext=w*(1+ +v.increment/100),next=Math.round(rawNext/2.5)*2.5;
 const plates=load=>{let side=(load-bar)/2;const out=[];for(const p of[25,20,15,10,5,2.5,1.25]){while(side>=p-1e-9){out.push(p);side-=p}}return out};
 const warm=[0.4,0.6,0.8].map(f=>({load:Math.round(w*f/2.5)*2.5,reps:f<0.5?8:f<0.7?5:3}));
 return{epley,brzycki,oneRM,table,next,nextPlates:plates(next),warm,
  summary:`Est. 1RM ${fmt(oneRM,1)} kg · next target ${next} kg`}}
function sample(){return{values:{weight:80,reps:5,bar:20,increment:2.5},entries:[]}}
function test(){const r=compute({weight:100,reps:1,bar:20,increment:2.5});
 return Math.abs(r.epley-103.33)<0.01&&r.next===102.5&&r.table[4].pct===80}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">≈ ${fmt(r.oneRM,1)} kg</div>
<p>Estimated 1RM (Epley ${fmt(r.epley,1)} · Brzycki ${fmt(r.brzycki,1)}). Estimates get shakier above ~10 reps.</p>
<p><strong>Next session:</strong> ${r.next} kg — plates per side: ${r.nextPlates.join(" + ")||"bar only"} kg</p>
<h3>Warm-up ramp</h3><p>${r.warm.map(w=>`${w.load} kg × ${w.reps}`).join(" → ")}</p>
<table><thead><tr><th>% of 1RM</th><th>Load (kg)</th></tr></thead><tbody>
${r.table.map(t=>`<tr><td>${t.pct}%</td><td>${t.load}</td></tr>`).join("")}</tbody></table>`;
"""),

 dict(slug="mobilityflow", name="Mobility Flow", cat="Health · Mobility",
  tagline="Score how each joint feels today and get a time-boxed mobility routine weighted toward the stiffest areas.",
  features=["Deficit-weighted time allocation","Per-joint drill suggestions","Session total that fits your minutes","Before/after score snapshots"],
  disclaimer="Gentle movement guidance only — never force a painful range. See a physiotherapist for persistent issues.",
  fields=[("minutes","Minutes available","number",15),("neck","Neck/shoulders (1 stiff – 5 free)","range",3,["1","5","1"]),
          ("back","Back (1–5)","range",3,["1","5","1"]),("hips","Hips (1–5)","range",2,["1","5","1"]),
          ("ankles","Ankles/knees (1–5)","range",4,["1","5","1"]),("wrists","Wrists (1–5)","range",4,["1","5","1"])],
  core=r"""
const DRILLS={neck:"Slow neck half-circles + shoulder rolls",back:"Cat–cow + thread-the-needle",
 hips:"90/90 hip rotations + deep squat hold",ankles:"Knee-to-wall rocks + calf stretch",
 wrists:"Wrist circles + prayer stretch"};
function compute(v){const total=+v.minutes;if(total<3)throw new Error("Give the routine at least 3 minutes.");
 const joints=["neck","back","hips","ankles","wrists"].map(k=>({k,score:+v[k],deficit:6-+v[k]}));
 const sum=joints.reduce((a,j)=>a+j.deficit,0);
 let used=0;const plan=joints.map((j,i)=>{let mins=i===joints.length-1?total-used:Math.max(1,Math.round(total*j.deficit/sum));used+=mins;
  return{...j,mins,drill:DRILLS[j.k]}}).sort((a,b)=>b.mins-a.mins);
 const avg=joints.reduce((a,j)=>a+j.score,0)/joints.length;
 return{plan,avg,summary:`${total} min routine · average mobility ${fmt(avg,1)}/5 · focus: ${plan[0].k}`}}
function sample(){return{values:{minutes:15,neck:3,back:3,hips:2,ankles:4,wrists:4},entries:[]}}
function test(){const r=compute({minutes:15,neck:5,back:5,hips:1,ankles:5,wrists:5});
 return r.plan.reduce((a,p)=>a+p.mins,0)===15&&r.plan[0].k==="hips"}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${fmt(r.avg,1)}/5 average</div>
<table><thead><tr><th>Area</th><th>Score</th><th>Minutes</th><th>Drill</th></tr></thead><tbody>
${r.plan.map(p=>`<tr><td>${p.k}</td><td>${p.score}/5</td><td>${p.mins}</td><td>${esc(p.drill)}</td></tr>`).join("")}
</tbody></table><p class="muted small">Move slowly, breathe out into each position, stay in a pain-free range.</p>`;
"""),

 dict(slug="nutritionlabel", name="Nutrition Label Decoder", cat="Health · Food labels",
  tagline="Decode a packaged-food label with a transparent points system, allergen scan and optional barcode lookup.",
  features=["Transparent per-100g scoring (you see every point)","Allergen keyword scan of ingredients","Optional Open Food Facts barcode lookup (click-only)","Works fully offline with manual entry"],
  disclaimer="Educational label reading, not dietary or medical advice. Always check the physical label for allergens.",
  api_note="Optional lookup: Open Food Facts (free, no key, ODbL — attribution required, share-alike for adapted databases). Only runs when you press the button; manual entry always works offline.",
  fields=[("sugar","Sugar (g / 100g)","number",12),("salt","Salt (g / 100g)","number",0.8),
          ("satfat","Saturated fat (g / 100g)","number",3),("fiber","Fibre (g / 100g)","number",4),
          ("protein","Protein (g / 100g)","number",6),
          ("ingredients","Ingredients (paste)","textarea","Wheat flour, sugar, milk powder, hazelnuts, salt"),
          ("barcode","Barcode (optional lookup)","text","3017620422003")],
  core=r"""
const ALLERGENS=["milk","egg","peanut","hazelnut","almond","walnut","soy","wheat","gluten","fish","shellfish","sesame","mustard","celery","lupin","sulphite"];
function compute(v){const pts=[];
 const add=(label,val,points)=>pts.push({label,val,points});
 add("Sugar",+v.sugar,+v.sugar>22.5?-3:+v.sugar>12.5?-2:+v.sugar>5?-1:1);
 add("Salt",+v.salt,+v.salt>1.5?-3:+v.salt>0.75?-2:+v.salt>0.3?-1:1);
 add("Saturated fat",+v.satfat,+v.satfat>5?-3:+v.satfat>2.5?-2:+v.satfat>1.5?-1:1);
 add("Fibre",+v.fiber,+v.fiber>=6?2:+v.fiber>=3?1:0);
 add("Protein",+v.protein,+v.protein>=10?2:+v.protein>=5?1:0);
 const score=pts.reduce((a,p)=>a+p.points,0);
 const grade=score>=4?"A":score>=2?"B":score>=0?"C":score>=-3?"D":"E";
 const text=String(v.ingredients||"").toLowerCase();
 const found=ALLERGENS.filter(a=>text.includes(a));
 return{pts,score,grade,found,summary:`Grade ${grade} (${score} pts) · allergens flagged: ${found.join(", ")||"none"}`}}
function sample(){return{values:{sugar:12,salt:0.8,satfat:3,fiber:4,protein:6,ingredients:"Wheat flour, sugar, milk powder, hazelnuts, salt",barcode:"3017620422003"},entries:[]}}
function test(){const r=compute({sugar:2,salt:0.1,satfat:0.5,fiber:8,protein:12,ingredients:"oats, milk"});
 return r.grade==="A"&&r.found.includes("milk")&&r.score===7}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">Grade ${r.grade}</div><p>${r.score} points — every point explained:</p>
<table><thead><tr><th>Nutrient</th><th>Per 100g</th><th>Points</th></tr></thead><tbody>
${r.pts.map(p=>`<tr><td>${p.label}</td><td>${p.val}</td><td>${p.points>0?"+":""}${p.points}</td></tr>`).join("")}
</tbody></table>
<p><strong>Allergen keywords found:</strong> ${r.found.length?r.found.map(a=>`<span class="pill">${a}</span>`).join(""):"none in the pasted text"}</p>
<p><button class="btn ghost" id="off-lookup">Look up barcode (online, optional)</button></p>
<p id="off-out" class="muted small" aria-live="polite">Offline manual entry above always works. Lookup uses Open Food Facts (ODbL).</p>`;
""",
  extra_js=r"""
document.addEventListener("click",async e=>{if(e.target.id!=="off-lookup")return;
 const out=$("#off-out");const code=($('[data-field="barcode"]')||{}).value||"";
 if(!/^\d{8,14}$/.test(code.trim())){out.textContent="Enter a numeric barcode first.";return}
 out.textContent="Looking up…";
 try{const res=await fetch("https://world.openfoodfacts.org/api/v2/product/"+encodeURIComponent(code.trim())+".json");
  if(!res.ok)throw new Error(res.status);const d=await res.json();
  if(d.status!==1){out.textContent="Product not found in Open Food Facts — manual entry still works.";return}
  const p=d.product||{},n=p.nutriments||{};
  const set=(f,val)=>{const el=document.querySelector('[data-field="'+f+'"]');if(el&&val!==undefined)el.value=val};
  set("sugar",n.sugars_100g);set("salt",n.salt_100g);set("satfat",n["saturated-fat_100g"]);
  set("fiber",n.fiber_100g);set("protein",n.proteins_100g);set("ingredients",p.ingredients_text||"");
  render();const o2=$("#off-out");if(o2)o2.textContent="Loaded: "+(p.product_name||code)+" — data © Open Food Facts contributors, ODbL. Verify against the physical label.";
 }catch(err){out.textContent="Lookup failed (offline?) — manual entry above still works."}});
"""),

 dict(slug="caregiverrelay", name="Caregiver Relay", cat="Health · Caregivers",
  tagline="Share the load: map weekly care tasks, split them fairly between helpers and protect respite time.",
  features=["Weekly care-hours total and fair split","Respite gap calculation","Self-check for overload signals","Printable relay plan for the fridge"],
  disclaimer="Planning and self-reflection aid — not a medical or psychological assessment. If you feel overwhelmed, local caregiver associations and your doctor can help.",
  fields=[("tasks","Tasks — one per line: name, hours/week","textarea","Meals and shopping, 6\nAppointments and transport, 4\nHousework, 5\nAdmin and paperwork, 2\nNight presence, 7"),
          ("helpers","Helpers available (including you)","number",3),
          ("respite","Respite hours you need weekly","number",6),
          ("sleep","Your sleep quality (1 poor – 5 good)","range",3,["1","5","1"]),
          ("owntime","Time for yourself (1 none – 5 plenty)","range",2,["1","5","1"])],
  core=r"""
function compute(v){const tasks=lines(v.tasks).map(l=>{const[name,h]=l.split(",");return{name:(name||"Task").trim(),h:Number(h)||0}});
 if(!tasks.length)throw new Error("Add at least one task with hours.");
 const total=tasks.reduce((a,t)=>a+t.h,0),helpers=Math.max(1,+v.helpers);
 const share=total/helpers,respiteGap=Math.max(0,+v.respite-(helpers-1)*share);
 const strain=Math.round((6-+v.sleep)+(6-+v.owntime)+Math.min(4,share/8));
 const level=strain<=5?"Sustainable for now":strain<=8?"Tight — protect respite and ask for one concrete help":"Overload signals — please reach out for support this week";
 return{tasks,total,share,respiteGap,strain,level,
  summary:`${total}h care/week · ${fmt(share,1)}h per helper · strain check ${strain}/14`}}
function sample(){return{values:{tasks:"Meals and shopping, 6\nAppointments and transport, 4\nHousework, 5\nAdmin and paperwork, 2\nNight presence, 7",helpers:3,respite:6,sleep:3,owntime:2},entries:[]}}
function test(){const r=compute({tasks:"A, 6\nB, 4",helpers:2,respite:3,sleep:5,owntime:5});
 return r.total===10&&r.share===5&&r.respiteGap===0}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.total}h / week</div>
<p>Fair share: <strong>${fmt(r.share,1)}h per helper</strong>. Respite gap: ${fmt(r.respiteGap,1)}h still uncovered.</p>
<p><span class="pill">Strain self-check ${r.strain}/14</span> ${esc(r.level)}</p>
<table><thead><tr><th>Task</th><th>Hours/week</th></tr></thead><tbody>
${r.tasks.map(t=>`<tr><td>${esc(t.name)}</td><td>${t.h}</td></tr>`).join("")}
</tbody></table><p><button class="btn ghost" onclick="window.print()">Print relay plan</button></p>`;
"""),
]
