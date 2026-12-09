# factory-screen example

Build steps (2.5D + 3D Blender/Three.js workflow): see
[`../references/BUILD_STEPS.md`](../references/BUILD_STEPS.md).

## Run

Open `index.html` in any browser. No build step, no dependencies.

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
- Alarms carry a level （高/中/低）, a recommended action, and a **确认**
  button; acknowledging one drops the KPI alarm count.

## What the demo shows

Hand-drawn inline SVG symbols on an isometric floor — no external images,
no copied symbol libraries — framed in an industrial dashboard layout:
top bar (title, running status, live clock, mode and link-simulation
buttons), KPI strip (output, pass rate, energy, alarms), side data rails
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

## Verification (recorded 2026-12-09)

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
