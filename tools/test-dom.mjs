#!/usr/bin/env node
// DOM smoke test: executes each app's full inline script against a minimal
// fake DOM seeded with the real field defaults from the HTML, verifying the
// initial render() path (resultHTML + extraRender) runs without throwing and
// produces non-empty result markup.
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const manifest = JSON.parse(readFileSync(join(ROOT, "manifest.json"), "utf8"));
let pass = 0, fail = 0;

function decode(s) {
  return s.replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
}
function stubEl(extra = {}) {
  return Object.assign({
    innerHTML: "", textContent: "", value: "", style: {}, dataset: {},
    classList: { add() {}, remove() {} },
    addEventListener() {}, click() {}, querySelector: () => stubEl(),
    getContext: () => new Proxy({}, { get: () => () => {} }),
    width: 640, height: 220, scrollHeight: 600,
  }, extra);
}

for (const app of manifest.apps) {
  const html = readFileSync(join(ROOT, app.file), "utf8");
  const script = html.match(/<script>\n([\s\S]*)\n<\/script>/)[1];
  // real field defaults
  const fields = [];
  for (const m of html.matchAll(/<(input|textarea|select)[^>]*data-field="([^"]+)"[^>]*>(?:([\s\S]*?)<\/\1>)?/g)) {
    const [, tag, name, inner] = m;
    const type = (m[0].match(/type="([^"]+)"/) || [])[1] || (tag === "textarea" ? "textarea" : "text");
    let value = (m[0].match(/value="([^"]*)"/) || [])[1];
    if (tag === "textarea") value = decode(inner || "");
    if (tag === "select") {
      const sel = (inner || "").match(/<option value="([^"]*)" selected/);
      value = sel ? sel[1] : ((inner || "").match(/<option value="([^"]*)"/) || [])[1] || "";
    }
    fields.push(stubEl({ dataset: { field: name }, type, value: decode(value ?? "") }));
  }
  const byId = {};
  const document = {
    querySelector(sel) {
      const f = sel.match(/data-field="([^"]+)"/);
      if (f) return fields.find(x => x.dataset.field === f[1]) || stubEl();
      if (!byId[sel]) byId[sel] = stubEl();
      return byId[sel];
    },
    querySelectorAll(sel) { return sel.includes("data-field") ? fields : []; },
    addEventListener() {},
    createElement: () => stubEl(),
    body: stubEl(),
  };
  const store = {};
  const sandbox = {
    document, console, setInterval, clearInterval, setTimeout, clearTimeout,
    localStorage: {
      getItem: k => store[k] ?? null,
      setItem: (k, v) => { store[k] = v; },
    },
    getComputedStyle: () => ({ getPropertyValue: () => "#3366cc" }),
    URL, Blob, confirm: () => true,
  };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  try {
    vm.runInContext(script, sandbox);
    const result = byId["#result"]?.innerHTML || "";
    if (result.length > 40 && !result.includes("role=\"alert\"")) { pass++; }
    else { fail++; console.log(`✗ ${app.n} ${app.slug}: empty/error result: ${result.slice(0, 120)}`); }
  } catch (e) {
    fail++; console.log(`✗ ${app.n} ${app.slug}: ${e.message}`);
  }
}
console.log(`DOM smoke: ${pass}/40 apps render cleanly, ${fail} failed`);
process.exit(fail ? 1 : 0);
