# factory-screen example

Build steps (2.5D + 3D Blender/Three.js workflow): see
[`../references/BUILD_STEPS.md`](../references/BUILD_STEPS.md).

## Run

Live demo: <https://zhenzk.github.io/industrial-agent-skills/>

Or open `index.html` in any browser. No build step, no dependencies.

![factory-screen demo — sticky ISA-18.2 alarm banner, shelving countdown](screenshot.png)

- Click **Close valve** in the V-601 panel (right rail) — the valve first
  shows CLOSING for about 1 s (handwheel turns, stem drops), then settles
  CLOSED (handwheel grey and rotated, indicator red) and the pipe flow stops
  and dims. Click again to reopen (OPENING, then OPEN).
- Click **Stop conveyor** in the CV-301 panel (right rail) — the belt,
  rollers and yogurt cups stop. Click again to restart.
- Click a tank, the valve, the conveyor or the cold store on the floor
  (or a device panel title) — a detail card opens with the current value,
  setpoint, trend and that device's recent alarms. Click the × or the
  backdrop to close it.
- Click **高性能模式** (top right) — the screen switches to the ISA-101
  high-performance look: grey base, colour only for abnormal. Click again
  （墙屏模式） to go back to the dark-blue wall-display look.
- Click **模拟断线** (top right) — the mock data bus stops: values freeze,
  grey out and a "数据过期" badge appears. Click **恢复连接** to resume.
- The cold-storage panel (right rail) shows a mock 4.0 °C (range 2–6 °C).
- Alarms are sorted by ISA-18.2 priority (P1–P4 text badges, never colour
  alone). The banner above the KPI strip always shows the highest-priority
  unacknowledged alarm; the earliest alarm in the mock cascade is marked
  首报 (first-up). Each row states consequence, response deadline and a
  recommended action. **确认** acknowledges it; **搁置30分** shelves it for
  a visible mock 30 minutes, after which the banner falls through to the
  next priority until unshelved.

## What the demo shows

Hand-drawn inline SVG symbols on an isometric floor — no external images,
no copied symbol libraries — framed in an industrial dashboard layout:
top bar (title, running status, live clock, mode and link-simulation
buttons), an always-visible alarm banner, KPI strip (output, pass rate,
energy, alarms), side data rails
(fermentation readings left, device panels right), and a bottom readings
table (actual vs setpoint, aligned in columns). The rails wrap below the
floor on narrow screens.

Every reading carries an analog bar (normal band + limits, current value
marked; amber out of band, red beyond limits) and F-101 has a 30-point
trend chart. A mock data bus ticks every 2 s: the clock runs and values
drift slowly, keeping bars, trend, table and any open detail card in sync.

- Fermentation tanks F-101 / F-102: metal-gradient cylinder, lid with
  highlight, legs, outlet pipe, sight-glass level gauge, nameplate.
- On/off valve V-601: body, bonnet, stem and red handwheel with open/closed
  two-state visuals.
- Conveyor CV-301: frame, 8 spinning rollers, 4 yogurt cups travelling from
  the filler head into the packing box.
- Cold storage LK-401: cabinet, door with snowflake, digital 4.0 °C display,
  range 2–6 °C, status light and a slow-spinning fan.
- Floor layout (v0.1.5): the two tanks share one baseline at the back; one
  pipe run connects tank outlets → valve V-601 → elbow → pump P-201 → the
  filler head over the conveyor, with flanges and pipe supports; a thinner
  return / CIP pipe runs parallel back to the buffer tank B-301 in the
  lower-left corner. The cold store sits apart in the upper-right zone and
  the conveyor lies fully inside the floor. Dashed zone lines and
  发酵区 / 灌装区 / 冷链区 floor plates mark the three areas, inside a
  dashed floor frame. Pump and buffer tank are static decoration (no detail
  card); all v0.1.4 behaviour is unchanged.

## Verification (recorded 2026-12-10)

### v0.1.7 (2026-12-10) — sticky banner, shelving expiry, live demo

- The alarm banner is now `position: sticky` (stays at the viewport top
  while scrolling; z-index below the faceplate). Shelving records a
  `shelvedUntil` timestamp: the alarm row shows a live countdown
  （已搁置 · 剩余 mm:ss） and the alarm returns automatically when the
  30 minutes expire (checked on the 2 s tick, even while the mock link is
  down). A narrow-screen media query (≤720 px) stacks the topbar, scales
  the floor and keeps everything inside the viewport.
- The demo is published on GitHub Pages:
  <https://zhenzk.github.io/industrial-agent-skills/>
- `example/test-dom.js` — **63 assertions, all passed** (new: sticky banner
  rule, remaining-time text, 30-minute expiry set, expiry auto-restores).
- Rendering checked from a real headless Chromium render (Electron under
  Xvfb): banner sticks at top:8 px after scrolling 700 px; shelved row
  shows the countdown; 375 px viewport has zero horizontal overflow after
  the media query (477 px before). Screenshot committed as
  `screenshot.png`. Not checked in a human's desktop browser.

### v0.1.6 (2026-12-10) — ISA-18.2 alarm presentation

- Always-visible alarm banner showing the highest-priority
  unacknowledged alarm; alarms sorted by P1–P4 priority with text badges
  (colour is never the only cue), consequence + response deadline on every
  row, first-up （首报） marking, visible 30-minute shelving (mock), and
  44 px minimum touch targets on the main controls. Faceplates carry the
  same priority/response wording. Mock data and 2–6 °C cold storage are
  unchanged.
- Basis checked 2026-12-10: HMI Library's ISA-18.2 practitioner guide
  (updated August 2026) — priority is response urgency from consequence +
  time available, and colour must not be the only cue; ASP Wiki's ISA-101
  guide (2025–2026 trends) — alarm banner, first-up indicator, visible
  shelving, 44 px touch targets.
- `index.html` parsed with Python's `html.parser` — no unclosed tags.
- Inline script passes `node --check`.
- `example/test-dom.js` — **59 assertions, all passed**, including banner
  priority/first-up, priority sorting, consequence/response text,
  shelve → banner falls through → unshelve restores, faceplate priority
  wording, and the 44 px touch-target rule.
- Visual rendering in a real browser was not checked on this VM — please
  open the demo and judge the banner and alarm rows visually.

### v0.1.5 (2026-12-09) — floor layout straightened and enriched

- Floor only: both tanks aligned on one baseline; pipe rebuilt as a single
  run (tank outlets → valve → elbow → pump → filler head) with flanges and
  supports, so closing the valve still dims and stops the whole run;
  return / CIP thin pipe in parallel back to the new buffer tank B-301;
  pump P-201 added on the vertical pipe run; cold store moved to the
  upper-right zone, clear of the conveyor; conveyor pulled fully inside the
  floor; dashed zone lines + 发酵区 / 灌装区 / 冷链区 floor plates + inset
  dashed floor frame. No JS or CSS changed; new elements are static only.
- Geometry checked numerically from the markup: tank bases both at floor
  y=150, valve pipe-through on the pipe centreline, pump centred on the
  vertical pipe run, cold store clear of the conveyor, conveyor inside the
  640×360 floor, return pipe meeting the buffer tank.
- `index.html` parsed with Python's `html.parser` — no unclosed tags.
- Inline script passes `node --check`.
- `example/test-dom.js` — **49 assertions, all passed** (unchanged).
- Self-containment check: no `http(s)://` URLs, no `<img>` / `<link>` /
  `script src`; only internal `url(#…)` references; all 78 element ids
  unique.
- `scripts/check_repo.py` all green; the other three JS examples pass in
  mock mode (MQTT 5/5, cold-chain 3 breaches by design, Modbus good table
  passes / bad table reports exactly 3 errors); `skills-ref validate`
  "Valid skill" for all four skills.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.

### v0.1.4 (2026-12-09) — ISA-101 audit fixes

- High-performance mode toggle (wall mode ↔ ISA-101 grey mode, colour only
  for abnormal), analog bars with normal band and limits on every reading,
  30-point F-101 trend, device detail cards (faceplates), alarms with level /
  acknowledge / recommended action, mock data bus (2 s tick, live clock,
  drifting values), link-drop simulation with stale display, valve
  OPENING/CLOSING intermediate state (~1 s), viewport meta. SVG symbols
  unchanged.
- `index.html` parsed with Python's `html.parser` — no unclosed tags.
- Inline script passes `node --check`.
- `example/test-dom.js` — headless DOM-stub test, **49 assertions, all
  passed**: the 14 v0.1.1/v0.1.2 toggle assertions (valve intermediate state
  inserted before the settled state) plus mode switch, detail card open/close,
  alarm acknowledge (KPI count 2 → 1), link drop (values frozen, stale badge)
  and restore, out-of-band warn / beyond-limits bad colouring.
- Self-containment check: no `http(s)://` URLs, no `<img>` / `<link>` /
  `script src`; only internal `url(#…)` references; all 64 element ids
  unique.
- CI (`.github/workflows/ci.yml`) runs this test plus the other skills'
  examples and frontmatter checks on every push.
- `skills-ref validate` (reference validator, v0.1.5): "Valid skill" for
  all four skills, including this one.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.

### v0.1.2 (2026-12-09) — industrial dashboard layout

- Layout only: top bar, KPI strip, side data rails, bottom readings table.
  The v0.1.1 SVG symbols are unchanged.
- `index.html` parsed with Python's `html.parser` — no unclosed tags.
- Inline script passes `node --check`.
- Toggle logic exercised headlessly with a DOM stub, 4 clicks, 14 assertions,
  all passed (same assertions as v0.1.1; button IDs unchanged, only moved
  into the right-rail device panels).
- Self-containment check: no `http(s)://` URLs, no `<img>` / `<link>` /
  `script src`; only internal `url(#…)` references; all 24 element ids
  unique.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.

### v0.1.1 (2026-12-09) — realistic SVG symbols

- `index.html` parsed with Python's `html.parser` — no unclosed tags.
- Inline script passes `node --check`.
- Toggle logic exercised headlessly with a DOM stub, 4 clicks, 14 assertions,
  all passed: valve click 1 → CLOSED + pipe and valve both `.closed` +
  button becomes "Open valve"; conveyor click 1 → STOPPED + conveyor
  `.stopped` + button becomes "Start conveyor"; click 2 on each restores
  OPEN / RUNNING and clears the classes.
- Self-containment check: no `http(s)://` URLs, no `<img>` / `<link>` /
  `script src`; only internal `url(#…)` references; all 24 element ids
  unique.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.

### v0.1.0 (2026-12-09)

- `index.html` parsed with Python's `html.parser` — no unclosed tags, no
  malformed markup.
- Toggle logic exercised headlessly with a DOM stub: valve click 1 → CLOSED +
  pipe closed, click 2 → OPEN + pipe flowing; conveyor click 1 → STOPPED +
  belt stopped, click 2 → RUNNING + belt moving. All correct.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.
