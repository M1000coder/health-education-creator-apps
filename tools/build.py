#!/usr/bin/env python3
"""Build Wave 5: 40 single-file apps + catalogue + manifest + README + LICENSE."""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from framework import render_app, ROOT, APPS_DIR
import apps_health, apps_edu, apps_creator, apps_productivity, apps_access

ALL = (apps_health.APPS + apps_edu.APPS + apps_creator.APPS
       + apps_productivity.APPS + apps_access.APPS)
assert len(ALL) == 40, len(ALL)
assert len({a["slug"] for a in ALL}) == 40

os.makedirs(APPS_DIR, exist_ok=True)
manifest_apps = []
for i, app in enumerate(ALL, 1):
    app["key"] = f"wave5-{app['slug']}"
    fname = f"{i:02d}-{app['slug']}.html"
    with open(os.path.join(APPS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(render_app(app, i - 1))
    manifest_apps.append({
        "n": i, "slug": app["slug"], "name": app["name"], "category": app["cat"],
        "tagline": app["tagline"], "file": f"apps/{fname}",
        "storage_key": app["key"],
        "optional_api": "Open Food Facts (ODbL, click-only)" if app["slug"] == "nutritionlabel" else None,
        "features": app["features"],
    })

manifest = {
    "name": "Wave 5 — Health · Education · Creator · Productivity · Accessibility",
    "count": 40, "licence": "MIT", "offline": True, "anonymised": True,
    "apps": manifest_apps,
}
with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

cards = "\n".join(
    f'<article class="card" data-search="{html.escape((a["name"]+" "+a["category"]+" "+a["tagline"]).lower())}">'
    f'<div class="cat">{html.escape(a["category"])}</div>'
    f'<h2><a href="{a["file"]}">{a["n"]}. {html.escape(a["name"])}</a></h2>'
    f'<p>{html.escape(a["tagline"])}</p></article>'
    for a in manifest_apps)
cats = sorted({a["category"].split(" · ")[0] for a in manifest_apps})
cat_options = "".join(f'<option value="{html.escape(c.lower())}">{html.escape(c)}</option>' for c in cats)

index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="40 free offline single-file apps: health, education, creator, productivity, accessibility.">
<title>Wave 5 — 40 free offline apps</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#f6f4ef;color:#1d1a14;line-height:1.55}}
:focus-visible{{outline:3px solid #0b7a5c;outline-offset:2px}}
.skip{{position:absolute;left:-999px}}.skip:focus{{left:12px;top:12px;background:#fff;padding:8px 14px}}
.shell{{max-width:1120px;margin:0 auto;padding:24px 16px 56px}}
h1{{font-size:clamp(28px,5vw,44px);margin:0 0 6px}}
.controls{{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0}}
.controls>*{{flex:1 1 220px}}
input[type=search],select{{width:100%;padding:12px;border:1px solid #d8d2c4;border-radius:12px;min-height:48px;font:inherit;background:#fff}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:16px}}
.card{{background:#fff;border:1px solid #e3ddcf;border-radius:16px;padding:18px}}
.card h2{{margin:4px 0 8px;font-size:19px}}.card a{{color:#0b6e54;text-decoration:none}}
.card a:hover{{text-decoration:underline}}
.cat{{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#0b7a5c}}
.muted{{color:#6b6355}}
@media(max-width:820px){{.grid{{grid-template-columns:1fr}}}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to app list</a>
<div class="shell">
<header>
<div class="cat">Wave 5 · Free · Offline · MIT</div>
<h1>40 apps for health, learning, creating, working — and including everyone</h1>
<p class="muted">Every app is one self-contained HTML file. No account, no tracking, no build step.
Open any app straight from disk; your data stays in your browser and can be exported as JSON/CSV.</p>
</header>
<div class="controls">
<label>Search apps<input type="search" id="q" placeholder="e.g. captions, breathing, risk…" aria-label="Search apps"></label>
<label>Family<select id="cat" aria-label="Filter by family"><option value="">All families</option>{cat_options}</select></label>
</div>
<p id="count" aria-live="polite"></p>
<main id="main"><div class="grid" id="grid">
{cards}
</div></main>
<footer class="muted" style="margin-top:32px">
<p>Health apps are wellbeing/planning aids, never diagnosis or treatment.
One optional online feature exists (Open Food Facts barcode lookup, click-only, ODbL);
everything else works fully offline. See README.md for honest limits.</p>
</footer>
</div>
<script>
"use strict";
const q=document.querySelector("#q"),cat=document.querySelector("#cat"),
cards=[...document.querySelectorAll(".card")],count=document.querySelector("#count");
function filter(){{const needle=q.value.toLowerCase(),c=cat.value;let shown=0;
 for(const card of cards){{const ok=card.dataset.search.includes(needle)&&(!c||card.dataset.search.includes(c));
  card.style.display=ok?"":"none";if(ok)shown++}}
 count.textContent=shown+" of "+cards.length+" apps"}}
q.addEventListener("input",filter);cat.addEventListener("change",filter);filter();
</script>
</body>
</html>
"""
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index)

rows = "\n".join(
    f'| {a["n"]} | [{a["name"]}]({a["file"]}) | {a["category"]} | {a["tagline"]} |'
    for a in manifest_apps)
readme = f"""# Wave 5 — Health · Education · Creator · Productivity · Accessibility

40 free, MIT-licensed, anonymised single-file web apps. Each app is one
self-contained HTML file: no build step, no CDN, no account, no tracking.
Open `index.html` for the searchable catalogue, or open any file in `apps/`
directly from disk (`file://`) — everything works offline.

## How to use

1. Download this folder (or a single app file).
2. Open `index.html` in any modern browser and click an app.
3. Your data is stored in that browser's `localStorage` (one key per app).
   Use **Export JSON / CSV** inside each app to back up or move data;
   **Import** restores it. Clearing browser data erases local data — export first.

Every app is responsive (phone-first), keyboard accessible (skip link,
visible focus, labels, 44px touch targets, `prefers-reduced-motion`),
has its own colour identity, and ships sample data so the core flow can be
tried immediately. Each app contains a real engine (parser, simulator,
optimiser or analyser) with an embedded `Core.test()` self-check exercised
by `tools/test.mjs`.

## Families

- **Health & wellbeing (1–8)** — breathing, posture, eyes, sleep rhythm,
  strength, mobility, food labels, caregiver load. **Non-diagnostic**:
  planning and self-reflection aids only, with disclaimers in-app.
- **Advanced education (9–16)** — logic truth tables, statistics, electron
  configurations, argument mapping, shadowing, ear training, algorithms,
  exam error analysis.
- **Professional creation (17–24)** — audio trimming with waveform + WAV
  export, subtitles, thumbnails, brand kits, podcast chapters, icons,
  batch photo resizing, teleprompter.
- **Advanced productivity (25–32)** — decision matrices, critical path,
  energy planning, OKRs, risk register, RACI, deep-work analytics,
  contract clause flags (not legal advice).
- **Accessibility & inclusion (33–40)** — plain language, colour-vision
  simulation, caption quality, keyboard audit, fingerspelling, accessible
  documents, sensory planning, voice pad.

## Optional online feature (off by default, click-to-run)

Only **Nutrition Label Decoder** can touch the network, only when you press
its barcode-lookup button: Open Food Facts (free, no API key; database under
the Open Database License — attribution required, share-alike applies to
adapted databases; rate limits apply). Manual entry always works offline and
the app degrades gracefully with no connection. Speech features
(Shadowing Lab, EasyRead, Voice Pad) use the browser's built-in voices /
recognition when available; typing/tapping fallbacks always work.

## The 40 apps

| # | App | Category | What it does |
|---|-----|----------|--------------|
{rows}

## Honest limits

- Single-file local-first apps cannot sync between devices, send email,
  take payments or collaborate in real time — by design; export/import is
  the transfer mechanism.
- Health outputs are estimates and self-checks, never diagnosis, treatment
  or a substitute for professional care.
- Clause Checker flags phrases, it does not interpret law; Fingerspelling
  Trainer teaches the manual alphabet, not a sign language.
- Speech recognition/synthesis quality depends on the browser and OS.
- Colour-vision simulation and reading-ease scores are standard
  approximations, useful for comparison, not certification.
- Not yet tested on a real phone by a human — automated tests cover
  structure, logic and persistence (see TEST_REPORT.md).

## Rebuild & test

```bash
python3 tools/build.py   # regenerate apps/, index.html, manifest.json, README.md
node tools/test.mjs      # structure, a11y markers, offline purity, Core.test() per app
node tools/test-dom.mjs  # executes each app script, verifies clean initial render
```

## Licence

MIT — see `LICENSE`. No personal data, no brand names, no copied code:
every app is original and anonymised.
"""
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

licence = """MIT License

Copyright (c) 2026 Wave 5 contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
with open(os.path.join(ROOT, "LICENSE"), "w", encoding="utf-8") as f:
    f.write(licence)
print(f"Built {len(ALL)} apps + index + manifest + README + LICENSE")
