---
name: factory-screen
description: Scaffold a 2.5D manufacturing dashboard — isometric layout principles, realistic equipment symbols (not flat icons), a component checklist, drag-and-drop editor structure, and live valve/conveyor states. Use when the user asks for a factory monitoring screen, a 2.5D dashboard, equipment visualization, or a drag-and-drop industrial editor.
---

# factory-screen

## When to use

- The user wants a factory monitoring screen or a 2.5D dashboard for a plant.
- The user asks for a drag-and-drop screen editor or equipment symbols.
- The user says the prototype "doesn't look like real equipment" — that is a
  realism problem, not a feature problem; fix the symbols first.

## Principles

### 1. Isometric layout, not top-down

- Use a 2.5D isometric projection (e.g. `rotateX(60deg) rotateZ(45deg)` on the
  floor plane). Equipment sits on the floor grid; the material flow reads
  left-to-right in the order the product actually moves.
- One screen = one line or one workshop. Do not cram a whole plant onto one screen.
- Keep a fixed grid (e.g. 20 px) so components snap and align; free placement
  looks messy within a week.

### 2. Realistic symbols, not flat icons

- Symbols must look like the actual equipment: a valve looks like a valve, a
  tank looks like a tank. Flat pictogram icons read as "a diagram", not "my plant".
- Use shaded, photographic or carefully drawn symbols with highlights and shadows.
- Never copy paid symbol libraries (e.g. commercial industrial symbol packs).
  Use freely licensed symbols, or draw your own.
- Every symbol has states: running / stopped / alarm. A symbol that cannot show
  state is decoration, not monitoring.

### 3. Live state is the point

- A valve shows open/closed (and ideally opening/closing while it moves).
  A conveyor shows moving/stopped; product on the line moves only while it runs.
- Pipe flow animation follows the valve: open → flowing, closed → still and dimmed.
- A device that has not reported for 2× its expected interval shows "stale",
  not its last good value. The demo proves this with a "simulate link drop"
  button: values freeze, grey out, and a "stale" badge appears.
- Every value carries its context: an analog bar showing the normal band and
  limits, with the current value marked on it. A bare number with no range
  tells the operator nothing about whether it is drifting. Out of band turns
  amber, beyond limits turns red.

### 4. Industrial dashboard layout

- Frame the screen like a control-room display: top bar (title, status, time),
  KPI strip, side data rails, bottom readings table (actual vs setpoint,
  aligned in columns). The isometric floor stays in the centre; rails wrap
  below it on narrow screens.
- Panels: dark blue, thin blue border with corner brackets; readings as
  label-left / value-right rows, monospace numbers, green for normal.
- Offer a high-performance mode (ISA-101): a grey base where colour is
  reserved for abnormality. The dark-blue "wall display" look is for
  visitors and managers; the grey mode is for operators who stare at the
  screen all shift. One toggle switches between the two — do not ship only
  one of them.
- Drill down: clicking a device opens a detail card (faceplate) with its
  current value, setpoint, trend, and recent alarms. A screen with no
  drill-down is a poster, not a dashboard.
- Alarms carry a level (high / medium / low), an acknowledge button, and a
  recommended action. An alarm that only says "something is wrong" with no
  action is noise.

## Component checklist (one workshop screen)

- KPI row: output, yield / pass rate, energy, active alarms.
- Equipment list: name, status, key value per device.
- Flow line: tanks → processing → filling → packaging → cold storage, in order.
- Valve(s) with open/closed state; conveyor with running/stopped state.
- Cold storage panel with the correct standard (see the `cold-chain-monitor`
  skill — refrigerated storage is 2–6 °C).
- Alarm banner: only active alarms, newest first, with acknowledge.

## Editor structure

- `screens.json` (or a database table) stores components: `{ id, type, x, y, w, h, props, bindings }`.
- The editor edits that data, not pixels: drag moves `x/y`, the property panel
  edits `props`, and the data binding picks a source (MQTT topic, API, mock).
- Keep the viewer read-only: the viewer renders the same data the editor saves.
- Version the schema (`schemaVersion`) so old screens keep loading after upgrades.

## Common pitfalls

- **Flat icons**: the first thing users complain about. Fix symbols before adding features.
- **No state on symbols**: a valve that always looks the same is a picture, not a dashboard.
- **Bare numbers with no context**: a temperature with no normal band, limits
  or trend cannot be judged at a glance. Show the value on a bar with its
  normal band, and a trend next to it.
- **Colour always on**: if everything is green and cyan while normal, an alarm
  has nothing left to stand out with. Reserve saturated colour for abnormality
  (ISA-101); offer a high-performance grey mode.
- **Flow animation that ignores state**: cups moving on a stopped line destroy trust instantly.
- **Whole-plant screens**: unreadable at any zoom; split by workshop.
- **Hard-coded values in the layout**: values must come from data bindings, so the
  same screen works in mock mode and against live data.

## Example

`example/index.html` — a minimal static scaffold: an industrial dashboard
layout (top bar, KPI strip, side data rails, bottom readings table) around
one isometric floor panel, one clickable valve (open/closed, pipe flow
follows), one conveyor strip, and a cold-storage panel showing a mock
4.0 °C. No build step, no dependencies; open it in a browser.

v0.1.4 adds: a high-performance mode toggle (ISA-101 grey base, colour only
for abnormal), analog bars with normal band and limits on every reading plus
a 30-point trend for F-101, device detail cards (click a tank, the valve, the
conveyor or the cold store), alarms with level / acknowledge / recommended
action, a mock data bus ticking every 2 s (clock runs, values drift), a
"simulate link drop" button that freezes values and shows stale, and a valve
OPENING/CLOSING intermediate state of about 1 s.

For the full build sequence — 2.5D steps plus the seven-step Blender +
Three.js workflow for a real 3D dashboard — see
[`references/BUILD_STEPS.md`](references/BUILD_STEPS.md). Long reference
material lives under `references/` so this file stays short (progressive
disclosure: metadata, then instructions, then resources on demand).

## Verification

- `index.html` was parsed with Python's `html.parser` (no unclosed tags, no
  malformed markup) — see `example/README.md`.
- The toggle logic was exercised headlessly with a DOM stub
  (`example/test-dom.js`, 49 assertions, all passed): valve open/closed with
  the intermediate state, conveyor run/stopped, mode switch, detail card
  open/close, alarm acknowledge, link drop / stale, out-of-band colouring.
- CI (`.github/workflows/ci.yml`) runs the same checks on every push, plus
  the other three skills' examples in mock mode, frontmatter validation,
  and `skills-ref validate` for all four skills (all pass).
  Visual rendering in a real browser was not checked here.
