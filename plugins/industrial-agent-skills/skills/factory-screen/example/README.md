# factory-screen example

## Run

Open `index.html` in any browser. No build step, no dependencies.

- Click **Close valve** — the valve closes and the pipe flow stops and dims.
  Click again to reopen.
- Click **Stop conveyor** — the belt stops. Click again to restart.
- The cold-storage card shows a mock 4.0 °C (range 2–6 °C).

## Verification (recorded 2026-12-09)

- `index.html` parsed with Python's `html.parser` — no unclosed tags, no
  malformed markup.
- Toggle logic exercised headlessly with a DOM stub: valve click 1 → CLOSED +
  pipe closed, click 2 → OPEN + pipe flowing; conveyor click 1 → STOPPED +
  belt stopped, click 2 → RUNNING + belt moving. All correct.
- Visual rendering in a real browser was not checked on this VM (no browser
  here) — worth a quick look when opening the file.
