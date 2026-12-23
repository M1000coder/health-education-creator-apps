#!/usr/bin/env node
// Wave 5 tests: structure, a11y markers, offline purity, JS syntax,
// real business-logic test (Core.test) and sample/compute sanity per app.
import { readFileSync, readdirSync, existsSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const manifest = JSON.parse(readFileSync(join(ROOT, "manifest.json"), "utf8"));
const ALLOWED_HOSTS = ["world.openfoodfacts.org", "example.org"];
const FORBIDDEN = ["osc"+"ar", "m1000"+"coder", "um"+"i", "l'aban"+"don", "samuel "+"paty"];
let pass = 0, fail = 0;
const failures = [], perApp = [];
function check(cond, label) { if (cond) pass++; else { fail++; failures.push(label); } }

check(manifest.count === 40, "manifest count = 40");
check(existsSync(join(ROOT, "index.html")), "index.html exists");
check(existsSync(join(ROOT, "README.md")), "README exists");
check(existsSync(join(ROOT, "LICENSE")), "LICENSE exists");
const index = readFileSync(join(ROOT, "index.html"), "utf8");
check(index.includes('type="search"'), "catalogue is searchable");
const files = readdirSync(join(ROOT, "apps")).filter(f => f.endsWith(".html"));
check(files.length === 40, `40 app files (got ${files.length})`);
const slugs = new Set(manifest.apps.map(a => a.slug));
check(slugs.size === 40, "40 unique slugs");
// no duplicates vs wave1/wave2 filenames
for (const wave of ["wave1-life", "wave2-create-learn-work"]) {
  const dir = join(ROOT, "..", wave, "apps");
  if (existsSync(dir)) {
    const others = new Set(readdirSync(dir).map(f => f.replace(/^\d+-/, "").replace(".html", "")));
    const dup = [...slugs].filter(s => others.has(s));
    check(dup.length === 0, `no slug duplicates vs ${wave} (${dup.join(",")})`);
  }
}

const HELPERS = `
const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
const lines=s=>String(s||"").split(/\\n+/).map(x=>x.trim()).filter(Boolean);
const nums=s=>String(s||"").split(/[\\s,;]+/).map(Number).filter(x=>Number.isFinite(x));
const fmt=(n,d=2)=>Number(n||0).toLocaleString(undefined,{maximumFractionDigits:d});
const esc=s=>String(s??"");
`;

for (const app of manifest.apps) {
  const path = join(ROOT, app.file);
  const html = readFileSync(path, "utf8");
  const id = `${app.n} ${app.slug}`;
  let appPass = 0, appFail = 0;
  const c = (cond, label) => { check(cond, `${id}: ${label}`); cond ? appPass++ : appFail++; };

  c(html.startsWith("<!DOCTYPE html>"), "doctype");
  c(html.includes('name="viewport"'), "viewport");
  c(html.includes('lang="en"'), "lang");
  c(html.includes("Skip to main content"), "skip link");
  c(html.includes('aria-live="polite"'), "aria-live");
  c(html.includes(":focus-visible"), "visible focus");
  c(html.includes("@media(max-width:820px)"), "responsive breakpoint");
  c(html.includes("prefers-reduced-motion"), "reduced motion");
  c(html.includes(`const KEY="${app.storage_key}"`), "storage key");
  c(html.includes("btn-export") && html.includes("btn-import") && html.includes("btn-csv"), "import/export/csv");
  c(html.includes("btn-save"), "save snapshot");
  c(!/<script[^>]+src=/i.test(html), "no external script");
  c(!/<link[^>]+href=["']https?:/i.test(html), "no external stylesheet");
  c(!/<img[^>]+src=["']https?:/i.test(html), "no external image");
  const urls = [...html.matchAll(/https?:\/\/([a-z0-9.-]+)/gi)].map(m => m[1]);
  const bad = urls.filter(h => !ALLOWED_HOSTS.includes(h) && h !== "www.w3.org");
  c(bad.length === 0, `only whitelisted hosts (found ${bad.join(",")})`);
  if (!app.optional_api) c(!html.includes("fetch("), "no fetch (fully local)");
  const lower = html.toLowerCase();
  c(!FORBIDDEN.some(w => lower.includes(w)), "anonymised");
  c(html.length > 6000, `substantial file (${html.length} bytes)`);

  // JS syntax of the whole inline script
  const script = html.match(/<script>\n([\s\S]*)\n<\/script>/)[1];
  let syntaxOk = true;
  try { new vm.Script(script); } catch (e) { syntaxOk = false; failures.push(`${id}: syntax ${e.message}`); }
  c(syntaxOk, "JS syntax");

  // Extract and run the real Core engine
  const coreSrc = script.match(/const Core=\(\(\)=>\{([\s\S]*?)\n\}\)\(\);/)[1];
  const sandbox = {};
  vm.createContext(sandbox);
  let logicOk = false, sampleOk = false, summary = "";
  try {
    vm.runInContext(HELPERS + "const Core=(()=>{" + coreSrc + "})();this.Core=Core;", sandbox);
    logicOk = sandbox.Core.test() === true;
    const s = sandbox.Core.sample();
    sampleOk = s && Array.isArray(s.entries) && typeof s.values === "object";
    const r = sandbox.Core.compute(s.values);
    summary = r.summary || "";
    sampleOk = sampleOk && typeof summary === "string" && summary.length > 3;
    // persistence round-trip
    const round = JSON.parse(JSON.stringify(s));
    sampleOk = sampleOk && JSON.stringify(round) === JSON.stringify(s);
  } catch (e) { failures.push(`${id}: core error ${e.message}`); }
  c(logicOk, "Core.test() business logic");
  c(sampleOk, "sample + compute + persistence round-trip");
  perApp.push({ n: app.n, name: app.name, category: app.category, pass: appPass, fail: appFail, summary });
}

console.log(`\nWave 5 tests: ${pass} passed, ${fail} failed`);
for (const a of perApp) console.log(`  ${a.fail ? "✗" : "✓"} ${a.n}. ${a.name} (${a.category}) — ${a.pass} checks — ${a.summary}`);
if (failures.length) { console.log("\nFAILURES:"); failures.forEach(f => console.log("  - " + f)); }

const report = `# Wave 5 — Test report

Generated by \`node tools/test.mjs\` on ${new Date().toISOString().slice(0, 10)}.

**Result: ${pass} checks passed, ${fail} failed** across 40 apps.

Per app the suite verifies: doctype/viewport/lang, skip link, aria-live,
visible focus, responsive breakpoint, reduced-motion, localStorage key,
JSON/CSV export + import + save-snapshot, no external scripts/styles/images,
only whitelisted hosts (Open Food Facts for the one optional lookup, and
example.org inside sample text), no \`fetch(\` in fully-local apps,
anonymisation scan, full inline-JS syntax, the app's own \`Core.test()\`
business-logic assertions, and sample-data compute + JSON persistence
round-trip. Slug uniqueness is also checked against wave 1 and wave 2.

| # | App | Category | Checks | Sample result |
|---|-----|----------|--------|---------------|
${perApp.map(a => `| ${a.n} | ${a.name} | ${a.category} | ${a.pass}✓ ${a.fail ? a.fail + "✗" : ""} | ${a.summary} |`).join("\n")}

${failures.length ? "## Failures\n\n" + failures.map(f => "- " + f).join("\n") : "No failures."}

Not covered by automation: real-phone rendering, speech recognition/synthesis
quality, audio-file decoding in each browser, and human usability. Those need
a manual pass before any publication.
`;
writeFileSync(join(ROOT, "TEST_REPORT.md"), report);
process.exit(fail ? 1 : 0);
