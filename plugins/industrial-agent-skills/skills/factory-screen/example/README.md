# factory-screen example

## Run

Open `index.html` in any browser. No build step, no dependencies.

- Click **Close valve** — the valve closes (handwheel turns grey and rotates,
  indicator turns red, stem drops) and the pipe flow stops and dims.
  Click again to reopen.
- Click **Stop conveyor** — the belt, rollers and yogurt cups stop. Click
  again to restart.
- The cold-storage card shows a mock 4.0 °C (range 2–6 °C).

## What the demo shows

Hand-drawn inline SVG symbols on an isometric floor — no external images,
no copied symbol libraries:

- Fermentation tanks F-101 / F-102: metal-gradient cylinder, lid with
  highlight, legs, outlet pipe, sight-glass level gauge, nameplate.
- On/off valve V-601: body, bonnet, stem and red handwheel with open/closed
  two-state visuals.
- Conveyor CV-301: frame, 8 spinning rollers, 4 yogurt cups travelling from
  the filler head into the packing box.
- Cold storage LK-401: cabinet, door with snowflake, digital 4.0 °C display,
  range 2–6 °C, status light and a slow-spinning fan.

## Verification (recorded 2026-12-09)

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
