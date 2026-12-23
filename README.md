# Wave 5 — Health · Education · Creator · Productivity · Accessibility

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
| 1 | [BreathPace](apps/01-breathpace.html) | Health · Breathing | Guided breathing patterns with exact phase timing — box, 4-7-8, coherent breathing or your own rhythm. |
| 2 | [PostureBreak](apps/02-posturebreak.html) | Health · Ergonomics | Turn a long desk day into a realistic break schedule with posture resets and movement snacks. |
| 3 | [EyeRest 20-20-20](apps/03-eyerest.html) | Health · Eyes | The 20-20-20 rule made practical: plan screen breaks, distance targets and blink resets for your day. |
| 4 | [Circadian Light](apps/04-circadianlight.html) | Health · Sleep rhythm | Plan daylight, dimming, caffeine cutoff and wind-down around your wake and sleep times. |
| 5 | [Strength Progression](apps/05-strengthprogression.html) | Health · Training | Estimate your one-rep max, get exact percentage loads and a sensible next-session target with plate maths. |
| 6 | [Mobility Flow](apps/06-mobilityflow.html) | Health · Mobility | Score how each joint feels today and get a time-boxed mobility routine weighted toward the stiffest areas. |
| 7 | [Nutrition Label Decoder](apps/07-nutritionlabel.html) | Health · Food labels | Decode a packaged-food label with a transparent points system, allergen scan and optional barcode lookup. |
| 8 | [Caregiver Relay](apps/08-caregiverrelay.html) | Health · Caregivers | Share the load: map weekly care tasks, split them fairly between helpers and protect respite time. |
| 9 | [ProofSteps Logic](apps/09-proofsteps.html) | Education · Logic | Type a logic expression and get its full truth table, tautology check and plain-English reading. |
| 10 | [StatsLab](apps/10-statslab.html) | Education · Statistics | Paste a dataset and get honest descriptive statistics: centre, spread, quartiles, outliers and a histogram. |
| 11 | [OrbitalLab](apps/11-orbitallab.html) | Education · Chemistry | Enter an atomic number and build its electron configuration shell by shell, with valence and period. |
| 12 | [Argument Mapper](apps/12-argumentmapper.html) | Education · Critical thinking | Map an essay's claims, evidence and counter-arguments, then spot weak links and fallacy bait. |
| 13 | [Shadowing Lab](apps/13-shadowinglab.html) | Education · Languages | Listen, repeat, and measure exactly which words you missed — word-error-rate scoring for speaking practice. |
| 14 | [Ear Trainer](apps/14-eartrainer.html) | Education · Music | Train interval recognition with real synthesized tones, frequency ratios and a scored quiz. |
| 15 | [Algo Visualizer](apps/15-algovisualizer.html) | Education · Computer science | Watch bubble sort and binary search think — every comparison and swap counted, step by step. |
| 16 | [Exam Error Log](apps/16-errorlog.html) | Education · Study skills | Turn marked work into a system: classify mistakes, rank what to fix first, and schedule spaced redos. |
| 17 | [AudioTrim Studio](apps/17-audiotrim.html) | Creator · Audio | Load a recording, see its waveform, trim and fade it, and export a clean WAV — all on your device. |
| 18 | [Subtitle Studio](apps/18-subtitlestudio.html) | Creator · Video | Parse, shift, check and re-export SRT subtitles — reading-speed warnings included. |
| 19 | [Thumbnail Lab](apps/19-thumbnaillab.html) | Creator · Video | Design a readable video thumbnail: contrast-checked text, safe zones and one-click PNG export. |
| 20 | [Brand Kit Board](apps/20-brandkitboard.html) | Creator · Branding | Turn three colours into a mini brand system: tints, shades, contrast pairs and ready CSS variables. |
| 21 | [Podcast Chapters](apps/21-podcastchapters.html) | Creator · Podcasting | Build episode chapters with durations, validate timestamps and export Podcasting 2.0 chapter JSON. |
| 22 | [Icon Forge](apps/22-iconforge.html) | Creator · Icons | Draw a crisp 12×12 icon on a grid, check its symmetry, and export clean production SVG. |
| 23 | [Photo Batch Resizer](apps/23-photobatch.html) | Creator · Photo | Resize and compress a whole batch of photos locally — with exact output sizes before you commit. |
| 24 | [Teleprompter Pro](apps/24-teleprompter.html) | Creator · Video | Turn a script into a smooth scrolling prompter timed to your speaking speed, with mirror mode. |
| 25 | [Decision Matrix](apps/25-decisionmatrix.html) | Productivity · Decisions | Weighted scoring for hard choices — with a sensitivity check that shows how fragile the winner is. |
| 26 | [Critical Path Planner](apps/26-criticalpath.html) | Productivity · Projects | Real CPM scheduling: earliest starts, slack per task, and the critical path that decides your deadline. |
| 27 | [Energy Planner](apps/27-energyplanner.html) | Productivity · Planning | Schedule tasks into the day by energy, not just time — deep work when you're sharp, admin when you're not. |
| 28 | [OKR Compass](apps/28-okrcompass.html) | Productivity · Goals | Track objectives and key results with weighted progress, confidence and the pace needed to land on time. |
| 29 | [Risk Register](apps/29-riskregister.html) | Productivity · Risk | Score project risks on a 5×5 matrix, price the exposure, and check whether mitigations pay for themselves. |
| 30 | [RACI Board](apps/30-raciboard.html) | Productivity · Teams | Check who is Responsible, Accountable, Consulted and Informed — and catch overloaded people and ownerless tasks. |
| 31 | [Deep Work Analytics](apps/31-deepworkanalytics.html) | Productivity · Focus | Measure real focus: effective minutes after interruption costs, session quality and weekly trend. |
| 32 | [Clause Checker](apps/32-clausechecker.html) | Productivity · Contracts | Paste contract text and get plain-language flags for the clauses that usually bite — plus questions to ask. |
| 33 | [EasyRead Studio](apps/33-easyreadstudio.html) | Accessibility · Plain language | Make text genuinely easier to read: reading-ease score, long-sentence finder and a large-print preview. |
| 34 | [Colour Vision Simulator](apps/34-colorvisionsim.html) | Accessibility · Colour | See your palette through deuteranopia, protanopia and tritanopia — and find colours that collide. |
| 35 | [Caption Quality Checker](apps/35-captionquality.html) | Accessibility · Captions | Audit captions against broadcast-style rules: reading speed, line length, duration and gaps. |
| 36 | [Keyboard Nav Audit](apps/36-keyboardnavaudit.html) | Accessibility · Web | Paste HTML and audit its keyboard journey: focus order, tabindex traps, missing labels and alt text. |
| 37 | [Fingerspelling Trainer](apps/37-fingerspelling.html) | Accessibility · Sign language | Learn the manual alphabet with handshape descriptions, word drills and a scored letter quiz. |
| 38 | [Accessible Doc Converter](apps/38-accessibledoc.html) | Accessibility · Documents | Convert Markdown into semantic, screen-reader-friendly HTML with a table of contents and structure checks. |
| 39 | [Sensory-Friendly Planner](apps/39-sensoryplanner.html) | Accessibility · Neurodiversity | Budget the day's sensory load like energy: spot overload windows and place recovery breaks before them. |
| 40 | [Voice Control Pad](apps/40-voicepad.html) | Accessibility · Voice & motor | Big-target command pad with speech output and optional voice input — built for hands-free moments. |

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
