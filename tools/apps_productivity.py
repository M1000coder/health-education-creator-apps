#!/usr/bin/env python3
"""Wave 5 — Advanced productivity. Original code, MIT."""

APPS = [
 dict(slug="decisionmatrix", name="Decision Matrix", cat="Productivity · Decisions",
  tagline="Weighted scoring for hard choices — with a sensitivity check that shows how fragile the winner is.",
  features=["Criteria weights normalised automatically","Ranked options with per-criterion breakdown","Sensitivity: points needed to flip the result","Exportable rationale for stakeholders"],
  fields=[("criteria","Criteria — one per line: name, weight","textarea","Cost, 3\nQuality, 5\nSpeed, 2\nRisk, 4"),
          ("options","Options — one per line: name, scores in criteria order (0–10)","textarea",
           "Option A, 8, 7, 6, 5\nOption B, 5, 9, 8, 7\nOption C, 9, 5, 9, 4")],
  core=r"""
function compute(v){const crit=lines(v.criteria).map(l=>{const[n,w]=l.split(",");
 return{name:(n||"Criterion").trim(),w:Number(w)||1}});
 if(crit.length<2)throw new Error("Add at least two criteria.");
 const wSum=crit.reduce((a,c)=>a+c.w,0);
 const opts=lines(v.options).map(l=>{const parts=l.split(",").map(x=>x.trim());
  const scores=parts.slice(1).map(Number);
  const total=crit.reduce((a,c,i)=>a+(scores[i]||0)*c.w/wSum,0);
  return{name:parts[0],scores,total}});
 if(opts.length<2)throw new Error("Add at least two options.");
 opts.sort((a,b)=>b.total-a.total);
 const margin=opts[0].total-opts[1].total;
 return{crit,opts,margin,robust:margin>0.75,
  summary:`Winner: ${opts[0].name} (${fmt(opts[0].total,2)}/10) · margin ${fmt(margin,2)}`}}
function sample(){return{values:{criteria:"Cost, 3\nQuality, 5",options:"A, 8, 7\nB, 5, 9"},entries:[]}}
function test(){const r=compute({criteria:"X, 1\nY, 1",options:"A, 10, 0\nB, 4, 4"});
 return r.opts[0].name==="A"&&r.opts[0].total===5&&Math.abs(r.margin-1)<1e-9}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat" style="font-size:24px">🏆 ${esc(r.opts[0].name)}</div>
<p>Margin over runner-up: ${fmt(r.margin,2)} points — ${r.robust?"a robust win":"a fragile win: small score changes flip it. Argue the scores, not the total."}</p>
<table><thead><tr><th>Option</th>${r.crit.map(c=>`<th>${esc(c.name)} (×${c.w})</th>`).join("")}<th>Weighted</th></tr></thead><tbody>
${r.opts.map(o=>`<tr><td><strong>${esc(o.name)}</strong></td>${o.scores.map(s=>`<td>${s}</td>`).join("")}<td><strong>${fmt(o.total,2)}</strong></td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="criticalpath", name="Critical Path Planner", cat="Productivity · Projects",
  tagline="Real CPM scheduling: earliest starts, slack per task, and the critical path that decides your deadline.",
  features=["Dependency graph with cycle detection","Forward + backward pass (ES/EF/LS/LF)","Slack per task, critical path highlighted","What-if: change a duration, see the deadline move"],
  fields=[("tasks","Tasks — one per line: name, days, depends-on (comma list or -)","textarea",
           "Design, 5, -\nPrototype, 4, Design\nContent, 6, Design\nBuild, 8, Prototype\nReview, 3, Build, Content\nLaunch, 1, Review")],
  core=r"""
function compute(v){const tasks={};
 for(const l of lines(v.tasks)){const parts=l.split(",").map(x=>x.trim());
  const[name,days,...deps]=parts;
  tasks[name]={name,days:Number(days)||1,deps:deps.filter(d=>d&&d!=="-")}}
 const names=Object.keys(tasks);
 if(names.length<2)throw new Error("Add at least two tasks.");
 for(const t of Object.values(tasks))for(const d of t.deps)
  if(!tasks[d])throw new Error("Unknown dependency: "+d);
 const order=[],state={};
 function visit(n){if(state[n]===2)return;if(state[n]===1)throw new Error("Dependency cycle at "+n);
  state[n]=1;tasks[n].deps.forEach(visit);state[n]=2;order.push(n)}
 names.forEach(visit);
 order.forEach(n=>{const t=tasks[n];
  t.es=t.deps.length?Math.max(...t.deps.map(d=>tasks[d].ef)):0;t.ef=t.es+t.days});
 const duration=Math.max(...order.map(n=>tasks[n].ef));
 [...order].reverse().forEach(n=>{const t=tasks[n];
  const succ=names.filter(m=>tasks[m].deps.includes(n));
  t.lf=succ.length?Math.min(...succ.map(m=>tasks[m].ls)):duration;t.ls=t.lf-t.days;
  t.slack=t.ls-t.es;t.critical=t.slack===0});
 const list=order.map(n=>tasks[n]);
 return{tasks:list,duration,critical:list.filter(t=>t.critical).map(t=>t.name),
  summary:`Project ${duration} days · critical: ${list.filter(t=>t.critical).map(t=>t.name).join(" → ")}`}}
function sample(){return{values:{tasks:"Design, 5, -\nBuild, 8, Design\nLaunch, 1, Build"},entries:[]}}
function test(){const r=compute({tasks:"A, 3, -\nB, 2, A\nC, 5, A\nD, 1, B, C"});
 return r.duration===9&&r.critical.join(",")==="A,C,D"&&r.tasks.find(t=>t.name==="B").slack===3}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.duration} days</div>
<p><strong>Critical path:</strong> ${r.critical.map(esc).join(" → ")} — any delay here delays launch.</p>
<table><thead><tr><th>Task</th><th>Days</th><th>Earliest</th><th>Latest</th><th>Slack</th></tr></thead><tbody>
${r.tasks.map(t=>`<tr${t.critical?' style="font-weight:700"':""}><td>${t.critical?"🔴 ":""}${esc(t.name)}</td><td>${t.days}</td>
<td>day ${t.es}–${t.ef}</td><td>day ${t.ls}–${t.lf}</td><td>${t.slack}d</td></tr>`).join("")}
</tbody></table><p class="muted small">Slack is free float: tasks with slack can slip that many days safely.</p>`;
"""),

 dict(slug="energyplanner", name="Energy Planner", cat="Productivity · Planning",
  tagline="Schedule tasks into the day by energy, not just time — deep work when you're sharp, admin when you're not.",
  features=["Energy-aware greedy assignment","Unplaced tasks flagged with reasons","Day timeline with load per block","Mismatch warnings (hard task, low energy)"],
  fields=[("blocks","Day blocks — one per line: name, minutes, energy 1-5","textarea",
           "Morning focus, 120, 5\nLate morning, 90, 4\nAfter lunch dip, 60, 2\nAfternoon, 120, 3\nEvening wrap-up, 45, 2"),
          ("tasks","Tasks — one per line: name, minutes, energy needed 1-5","textarea",
           "Write proposal, 90, 5\nTeam standup prep, 30, 3\nInbox zero, 45, 2\nBudget review, 60, 4\nBook travel, 20, 1\nDesign critique, 60, 4")],
  core=r"""
function compute(v){const parse=(s)=>lines(s).map(l=>{const[n,m,e]=l.split(",");
 return{name:(n||"").trim(),mins:Number(m)||0,energy:clamp(Number(e)||3,1,5)}});
 const blocks=parse(v.blocks).map(b=>({...b,left:b.mins,assigned:[]}));
 const tasks=parse(v.tasks).sort((a,b)=>b.energy-a.energy||b.mins-a.mins);
 if(!blocks.length||!tasks.length)throw new Error("Add blocks and tasks.");
 const unplaced=[];
 for(const t of tasks){
  const fit=blocks.filter(b=>b.left>=t.mins)
   .sort((a,b)=>Math.abs(a.energy-t.energy)-Math.abs(b.energy-t.energy))[0];
  if(fit){fit.left-=t.mins;fit.assigned.push({...t,mismatch:Math.abs(fit.energy-t.energy)>=3})}
  else unplaced.push(t)}
 const placed=tasks.length-unplaced.length;
 return{blocks,unplaced,placed,total:tasks.length,
  summary:`${placed}/${tasks.length} tasks placed by energy · ${unplaced.length} unplaced`}}
function sample(){return{values:{blocks:"Morning, 120, 5\nAfternoon, 120, 3",tasks:"Deep work, 90, 5\nEmail, 30, 2"},entries:[]}}
function test(){const r=compute({blocks:"AM, 60, 5\nPM, 60, 2",tasks:"Hard, 60, 5\nEasy, 60, 1\nExtra, 30, 3"});
 return r.placed===2&&r.unplaced.length===1&&r.blocks[0].assigned[0].name==="Hard"}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.placed}/${r.total} placed</div>
${r.blocks.map(b=>`<h3>${esc(b.name)} <span class="muted small">energy ${"⚡".repeat(b.energy)} · ${b.left} min free</span></h3>
<div class="bar"><i style="width:${(b.mins-b.left)/b.mins*100}%"></i></div>
<ul class="clean">${b.assigned.map(t=>`<li>${t.mismatch?"⚠️ ":""}${esc(t.name)} — ${t.mins} min (needs ⚡${t.energy})</li>`).join("")||'<li class="muted">Empty</li>'}</ul>`).join("")}
${r.unplaced.length?`<p><strong>Unplaced:</strong> ${r.unplaced.map(t=>esc(t.name)).join(", ")} — the day is full; move or drop something.</p>`:""}`;
"""),

 dict(slug="okrcompass", name="OKR Compass", cat="Productivity · Goals",
  tagline="Track objectives and key results with weighted progress, confidence and the pace needed to land on time.",
  features=["Weighted KR progress per objective","Pace-needed vs pace-so-far","Confidence-adjusted forecast","At-risk flags before it's too late"],
  fields=[("krs","Key results — one per line: objective | KR | current | target | weight | confidence %","textarea",
           "Grow audience | Newsletter subscribers | 4200 | 6000 | 2 | 70\nGrow audience | Weekly active readers | 1800 | 3000 | 1 | 55\nShip quality | Crash-free sessions % | 98.2 | 99.5 | 2 | 80\nShip quality | Support tickets / week | 64 | 40 | 1 | 60"),
          ("elapsed","Quarter elapsed (%)","number",45)],
  core=r"""
function compute(v){const items=lines(v.krs).map(l=>{const[o,kr,cur,tgt,w,conf]=l.split("|").map(x=>(x||"").trim());
 const c=Number(cur),t=Number(tgt);
 const progress=t===0?0:clamp(c/t,0,1.2);
 return{objective:o||"Objective",kr:kr||"KR",cur:c,tgt:t,w:Number(w)||1,
  conf:clamp(Number(conf)||50,0,100),progress}});
 if(!items.length)throw new Error("Add at least one key result.");
 const objectives={};
 items.forEach(i=>{objectives[i.objective]=objectives[i.objective]||[];objectives[i.objective].push(i)});
 const elapsed=clamp(+v.elapsed,1,100)/100;
 const objs=Object.entries(objectives).map(([name,krs])=>{
  const wSum=krs.reduce((a,k)=>a+k.w,0);
  const progress=krs.reduce((a,k)=>a+k.progress*k.w,0)/wSum;
  const forecast=krs.reduce((a,k)=>a+k.progress*(k.conf/100)*k.w,0)/wSum;
  const paceNeeded=(1-progress)/Math.max(0.01,1-elapsed);
  return{name,krs,progress,forecast,paceNeeded,atRisk:progress<elapsed*0.8}});
 const overall=objs.reduce((a,o)=>a+o.progress,0)/objs.length;
 return{objs,overall,elapsed:elapsed*100,
  summary:`Overall ${fmt(overall*100,0)}% at ${v.elapsed}% of quarter · ${objs.filter(o=>o.atRisk).length} objective(s) at risk`}}
function sample(){return{values:{krs:"Grow | Subscribers | 4200 | 6000 | 2 | 70",elapsed:45},entries:[]}}
function test(){const r=compute({krs:"O | A | 50 | 100 | 1 | 100\nO | B | 100 | 100 | 1 | 50",elapsed:50});
 return Math.abs(r.overall-0.75)<1e-9&&Math.abs(r.objs[0].forecast-0.5)<1e-9}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${fmt(r.overall*100,0)}% overall</div>
<p>At ${r.elapsed}% of the quarter — ${r.overall*100>=r.elapsed?"on or ahead of pace ✅":"behind pace ⚠️"}.</p>
${r.objs.map(o=>`<h3>${esc(o.name)} ${o.atRisk?'<span class="pill">at risk</span>':""}</h3>
<div class="bar"><i style="width:${clamp(o.progress*100,0,100)}%"></i></div>
<p class="small muted">${fmt(o.progress*100,0)}% progress · confidence-adjusted forecast ${fmt(o.forecast*100,0)}% · needs ${fmt(o.paceNeeded*100,0)}% of remaining time at full pace</p>
<table><thead><tr><th>Key result</th><th>Now</th><th>Target</th><th>Progress</th><th>Confidence</th></tr></thead><tbody>
${o.krs.map(k=>`<tr><td>${esc(k.kr)}</td><td>${k.cur}</td><td>${k.tgt}</td><td>${fmt(k.progress*100,0)}%</td><td>${k.conf}%</td></tr>`).join("")}
</tbody></table>`).join("")}`;
"""),

 dict(slug="riskregister", name="Risk Register", cat="Productivity · Risk",
  tagline="Score project risks on a 5×5 matrix, price the exposure, and check whether mitigations pay for themselves.",
  features=["Probability × impact scoring with heat bands","Expected-cost exposure in currency","Mitigation ROI per risk","Top-risks briefing view"],
  fields=[("risks","Risks — one per line: name | probability % | impact 1-5 | cost if it happens | mitigation cost | new probability %","textarea",
           "Key supplier delays | 40 | 4 | 20000 | 3000 | 15\nScope creep | 60 | 3 | 12000 | 1000 | 35\nData breach | 10 | 5 | 150000 | 8000 | 4\nKey person leaves | 25 | 4 | 30000 | 5000 | 15")],
  core=r"""
function compute(v){const items=lines(v.risks).map(l=>{
 const[name,p,impact,cost,mit,newP]=l.split("|").map(x=>(x||"").trim());
 const prob=clamp(Number(p)||0,0,100),imp=clamp(Number(impact)||1,1,5);
 const exposure=prob/100*(Number(cost)||0);
 const newExposure=clamp(Number(newP)||prob,0,100)/100*(Number(cost)||0);
 const saving=exposure-newExposure,mitCost=Number(mit)||0;
 return{name:name||"Risk",prob,imp,score:Math.round(prob/20)*imp,exposure,
  mitCost,saving,roi:mitCost>0?saving/mitCost:0,worth:saving>mitCost}});
 if(!items.length)throw new Error("Add at least one risk.");
 items.sort((a,b)=>b.exposure-a.exposure);
 const totalExposure=items.reduce((a,i)=>a+i.exposure,0);
 const worthIt=items.filter(i=>i.worth);
 return{items,totalExposure,worthIt,
  summary:`${items.length} risks · expected exposure ${fmt(totalExposure,0)} · ${worthIt.length} mitigation(s) pay off`}}
function sample(){return{values:{risks:"Supplier delays | 40 | 4 | 20000 | 3000 | 15"},entries:[]}}
function test(){const r=compute({risks:"A | 50 | 5 | 10000 | 1000 | 10\nB | 10 | 1 | 1000 | 5000 | 5"});
 return r.items[0].exposure===5000&&r.items[0].worth===true&&r.items[1].worth===false}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${fmt(r.totalExposure,0)} expected exposure</div>
<p>Probability-weighted cost across all risks. Mitigations that pay for themselves: <strong>${r.worthIt.map(i=>esc(i.name)).join(", ")||"none"}</strong>.</p>
<table><thead><tr><th>Risk</th><th>Prob.</th><th>Impact</th><th>Exposure</th><th>Mitigation ROI</th></tr></thead><tbody>
${r.items.map(i=>`<tr><td>${i.score>=15?"🔴":i.score>=8?"🟠":"🟢"} ${esc(i.name)}</td><td>${i.prob}%</td>
<td>${"●".repeat(i.imp)}</td><td>${fmt(i.exposure,0)}</td>
<td>${i.worth?"✅":"—"} ${fmt(i.roi,1)}× (saves ${fmt(i.saving,0)} for ${fmt(i.mitCost,0)})</td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="raciboard", name="RACI Board", cat="Productivity · Teams",
  tagline="Check who is Responsible, Accountable, Consulted and Informed — and catch overloaded people and ownerless tasks.",
  features=["RACI validation (exactly one A per task)","Workload count per person","Overload and single-point-of-failure flags","Clean responsibility table to share"],
  fields=[("rows","One per line: task | R: name | A: name | C: names | I: names","textarea",
           "Launch page | R: Ana | A: Ben | C: Cy, Dee | I: Team\nBudget sign-off | R: Ben | A: Ben | C: Ana | I: Finance\nSupport rota | R: Cy | A: Ana | C: Dee | I: Team\nPress release | R: Dee | A: Ana, Ben | C: Cy | I: Team"),
          ("capacity","Max R/A roles per person before overload","number",3)],
  core=r"""
function parseRole(part){const m=String(part||"").match(/([RACI])\s*:\s*(.*)/i);
 return m?{role:m[1].toUpperCase(),names:m[2].split(",").map(x=>x.trim()).filter(Boolean)}:null}
function compute(v){const tasks=lines(v.rows).map(l=>{const[task,...rest]=l.split("|").map(x=>x.trim());
 const roles={R:[],A:[],C:[],I:[]};
 rest.forEach(p=>{const r=parseRole(p);if(r)roles[r.role]=r.names});
 return{task,roles}});
 if(!tasks.length)throw new Error("Add at least one task.");
 const issues=[],load={};
 tasks.forEach(t=>{if(t.roles.A.length!==1)issues.push(`"${t.task}" has ${t.roles.A.length} Accountable (needs exactly 1)`);
  if(!t.roles.R.length)issues.push(`"${t.task}" has nobody Responsible`);
  [...t.roles.R,...t.roles.A].forEach(n=>load[n]=(load[n]||0)+1)});
 const overloaded=Object.entries(load).filter(([,n])=>n>+v.capacity)
  .map(([name,n])=>({name,n}));
 return{tasks,issues,load,overloaded,
  summary:`${tasks.length} tasks · ${issues.length} RACI issue(s) · overloaded: ${overloaded.map(o=>o.name).join(", ")||"nobody"}`}}
function sample(){return{values:{rows:"Launch | R: Ana | A: Ben | C: Cy | I: Team",capacity:3},entries:[]}}
function test(){const r=compute({rows:"T1 | R: Ana | A: Ana, Ben\nT2 | A: Ben",capacity:1});
 return r.issues.length===2&&r.overloaded.some(o=>o.name==="Ana")}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat" style="font-size:24px">${r.issues.length?r.issues.length+" issue(s) to fix":"✅ Clean RACI"}</div>
${r.issues.map(i=>`<p>⚠️ ${esc(i)}</p>`).join("")}
<p><strong>Load (R+A roles):</strong> ${Object.entries(r.load).map(([n,c])=>`<span class="pill">${esc(n)}: ${c}</span>`).join("")}</p>
${r.overloaded.length?`<p>🔥 Overloaded: ${r.overloaded.map(o=>esc(o.name)+" ("+o.n+")").join(", ")}</p>`:""}
<table><thead><tr><th>Task</th><th>R</th><th>A</th><th>C</th><th>I</th></tr></thead><tbody>
${r.tasks.map(t=>`<tr><td>${esc(t.task)}</td><td>${esc(t.roles.R.join(", "))}</td><td>${esc(t.roles.A.join(", "))}</td>
<td>${esc(t.roles.C.join(", "))}</td><td>${esc(t.roles.I.join(", "))}</td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="deepworkanalytics", name="Deep Work Analytics", cat="Productivity · Focus",
  tagline="Measure real focus: effective minutes after interruption costs, session quality and weekly trend.",
  features=["Interruption cost model (refocus penalty)","Effective vs clock minutes","Best session length from your data","Trend across logged days"],
  fields=[("sessions","Sessions — one per line: label | minutes | interruptions | depth 1-5","textarea",
           "Mon writing | 90 | 2 | 4\nMon code | 60 | 5 | 3\nTue writing | 120 | 1 | 5\nTue meetings prep | 45 | 3 | 2\nWed code | 90 | 2 | 4\nThu writing | 75 | 4 | 3"),
          ("penalty","Refocus penalty per interruption (min)","number",8)],
  core=r"""
function compute(v){const items=lines(v.sessions).map(l=>{
 const[label,mins,ints,depth]=l.split("|").map(x=>(x||"").trim());
 const m=Number(mins)||0,i=Number(ints)||0;
 const effective=Math.max(0,m-i*+v.penalty);
 return{label:label||"Session",mins:m,ints:i,depth:clamp(Number(depth)||3,1,5),
  effective,ratio:m?effective/m:0}});
 if(!items.length)throw new Error("Log at least one session.");
 const clock=items.reduce((a,i)=>a+i.mins,0),eff=items.reduce((a,i)=>a+i.effective,0);
 const best=[...items].sort((a,b)=>b.ratio*b.depth-a.ratio*a.depth)[0];
 const avgDepth=items.reduce((a,i)=>a+i.depth,0)/items.length;
 const half=Math.floor(items.length/2);
 const trend=half?items.slice(half).reduce((a,i)=>a+i.ratio,0)/(items.length-half)
  -items.slice(0,half).reduce((a,i)=>a+i.ratio,0)/half:0;
 return{items,clock,eff,ratio:clock?eff/clock:0,best,avgDepth,trend,
  summary:`${eff} effective of ${clock} clock min (${fmt(clock?eff/clock*100:0,0)}%) · best: ${best.label}`}}
function sample(){return{values:{sessions:"Writing | 90 | 2 | 4\nCode | 60 | 5 | 3",penalty:8},entries:[]}}
function test(){const r=compute({sessions:"A | 100 | 5 | 4\nB | 50 | 0 | 5",penalty:10});
 return r.eff===100&&r.clock===150&&r.best.label==="B"}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat">${r.eff} effective minutes</div>
<p>Of ${r.clock} clock minutes (${fmt(r.ratio*100,0)}% survived interruptions) · average depth ${fmt(r.avgDepth,1)}/5 ·
trend ${r.trend>=0?"↗ improving":"↘ slipping"} (${fmt(r.trend*100,0)} pts)</p>
<p><strong>Best session:</strong> ${esc(r.best.label)} — ${r.best.mins} min, depth ${r.best.depth}/5. Protect that setup.</p>
<table><thead><tr><th>Session</th><th>Clock</th><th>Interruptions</th><th>Effective</th></tr></thead><tbody>
${r.items.map(i=>`<tr><td>${esc(i.label)}</td><td>${i.mins}m</td><td>${i.ints}</td>
<td><div class="bar" style="min-width:90px"><i style="width:${i.ratio*100}%"></i></div>${i.effective}m</td></tr>`).join("")}
</tbody></table>`;
"""),

 dict(slug="clausechecker", name="Clause Checker", cat="Productivity · Contracts",
  tagline="Paste contract text and get plain-language flags for the clauses that usually bite — plus questions to ask.",
  features=["Red-flag clause scanner (auto-renew, penalties…)","Readability score of the document","Question list generated from what was found","Runs locally — contracts never leave your device"],
  disclaimer="Reading aid only, not legal advice. For anything significant, have a qualified professional review the contract.",
  fields=[("text","Contract text (paste)","textarea",
           "This agreement renews automatically for successive 12-month terms unless cancelled 90 days before renewal. The provider may modify fees at any time with 7 days notice. Early termination incurs a penalty equal to all remaining fees. Liability is unlimited for indirect damages. The provider may assign this agreement without consent. Disputes are subject to binding arbitration and a class action waiver.")],
  core=r"""
const FLAGS=[["renew automatically","Auto-renewal","How do I cancel, and by when exactly?"],
 ["modify fees","Unilateral price changes","Is there a cap or a free exit if prices rise?"],
 ["penalty","Termination penalty","What is the exact exit cost today?"],
 ["unlimited","Unlimited liability","Can liability be capped at fees paid?"],
 ["assign","Assignment without consent","Who could this contract be sold to?"],
 ["arbitration","Binding arbitration","Do I give up court access? Where?"],
 ["class action waiver","Class-action waiver","What rights am I waiving?"],
 ["perpetual","Perpetual licence/term","Does anything survive forever?"],
 ["sole discretion","Sole discretion","What objective criteria apply?"],
 ["indemnify","Indemnity clause","What exactly am I covering?"]];
function compute(v){const text=String(v.text||"");const lower=text.toLowerCase();
 const words=text.trim().split(/\s+/).filter(Boolean);
 if(words.length<10)throw new Error("Paste at least a paragraph of contract text.");
 const found=FLAGS.filter(([k])=>lower.includes(k))
  .map(([k,label,q])=>({k,label,q}));
 const sentences=text.split(/[.!?]+/).filter(s=>s.trim().length>2);
 const avgLen=words.length/Math.max(1,sentences.length);
 const readability=clamp(Math.round(100-avgLen*1.6),0,100);
 return{found,words:words.length,avgLen,readability,
  risk:found.length>=5?"High — negotiate or get advice":found.length>=2?"Medium — ask the questions below":"Low flag count — still read it fully",
  summary:`${found.length} red flag(s) · readability ${readability}/100 · ${words.length} words`}}
function sample(){return{values:{text:"This agreement renews automatically. Early termination incurs a penalty. Liability is unlimited."},entries:[]}}
function test(){const r=compute({text:"This contract will renew automatically each year and any early exit triggers a penalty clause for the customer."});
 return r.found.length===2&&r.words>10}
return{compute,sample,test};
""",
  result=r"""
return `<div class="stat" style="font-size:24px">${r.found.length} red flag(s)</div>
<p>${esc(r.risk)} · readability ${r.readability}/100 (avg sentence ${fmt(r.avgLen,0)} words)</p>
${r.found.length?`<table><thead><tr><th>Clause</th><th>Ask before signing</th></tr></thead><tbody>
${r.found.map(f=>`<tr><td>🚩 ${esc(f.label)}</td><td>${esc(f.q)}</td></tr>`).join("")}</tbody></table>`
:"<p>No known red-flag phrases found. Absence of flags is not a guarantee — read the whole document.</p>"}
<p class="muted small">Your text never leaves this browser tab.</p>`;
"""),
]
