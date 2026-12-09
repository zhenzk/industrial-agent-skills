# factory-screen example

Build steps (2.5D + 3D Blender/Three.js workflow): see
[`../BUILD_STEPS.md`](../BUILD_STEPS.md).

## Run

Open `index.html` in any browser. No build step, no dependencies.

- Click **Close valve** in the V-601 panel (right rail) — the valve closes
  (handwheel turns grey and rotates, indicator turns red, stem drops) and
  the pipe flow stops and dims. Click again to reopen.
- Click **Stop conveyor** in the CV-301 panel (right rail) — the belt,
  rollers and yogurt cups stop. Click again to restart.
- The cold-storage panel (right rail) shows a mock 4.0 °C (range 2–6 °C).

## What the demo shows

Hand-drawn inline SVG symbols on an isometric floor — no external images,
no copied symbol libraries — framed in an industrial dashboard layout:
top bar (title, running status, mock time), KPI strip (output, pass rate,
energy, alarms), side data rails (fermentation readings left, device panels
right), and a bottom readings table (actual vs setpoint, aligned in columns).
The rails wrap below the floor on narrow screens.

- Fermentation tanks F-101 / F-102: metal-gradient cylinder, lid with
  highlight, legs, outlet pipe, sight-glass level gauge, nameplate.
- On/off valve V-601: body, bonnet, stem and red handwheel with open/closed
  two-state visuals.
- Conveyor CV-301: frame, 8 spinning rollers, 4 yogurt cups travelling from
  the filler head into the packing box.
- Cold storage LK-401: cabinet, door with snowflake, digital 4.0 °C display,
  range 2–6 °C, status light and a slow-spinning fan.

## Verification (recorded 2026-12-09)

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
