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
- Alarms follow ISA-18.2 presentation discipline: priority is response
  urgency derived from consequence + time available, shown as P1–P4 text
  badges with consequence, response deadline, recommended action and an
  acknowledge button. Colour is never the only cue — the P-number (and a
  shape/position cue such as a first-up tag or left bar) must still read
  in greyscale. Keep an always-visible alarm banner showing the
  highest-priority unacknowledged alarm; mark the first-up alarm in a
  cascade; allow time-bound shelving only when the shelved state and its
  expiry stay visible. An alarm that only says "something is wrong" with
  no action is noise. Apply the ISA-18.2 / EEMUA 191 test before anything
  reaches the banner: if no operator action is needed, it is not an alarm
  — it is an event, and it belongs in the event log, not the alarm list.
  Trips and faults that stop equipment are their own category again.
  Only conditions that need a human response within a stated time get a
  priority, a consequence and a place in the banner; everything else is
  logged quietly. Promoting events into alarms is how alarm floods start.
  Design against the commonly quoted ISA-18.2 / EEMUA 191 performance
  targets: about 1 alarm per 10 minutes per operator in steady operation
  (≈150/day), more than 10 in 10 minutes is a flood, and the priority mix
  should stay near 80% low / 15% medium / 5% high — if everything is P1,
  nothing is. The design-time tools are deadband (clear inside the limit,
  not on it) and on-delay/persistence (a transient spike is an event);
  see the `cold-chain-monitor` skill for a worked example.
- Interactive controls need touch-sized targets (at least 44 px tall in
  this demo) and must not depend on hover-only affordances.

## Component checklist (one workshop screen)

- KPI row: output, yield / pass rate, energy, active alarms.
- Equipment list: name, status, key value per device.
- Flow line: tanks → processing → filling → packaging → cold storage, in order.
- Valve(s) with open/closed state; conveyor with running/stopped state.
- Cold storage panel with the correct standard (see the `cold-chain-monitor`
  skill — refrigerated storage is 2–6 °C).
- Alarm banner: always visible, shows the highest-priority
  unacknowledged alarm first; the alarm list is sorted by priority, marks
  first-up, and supports acknowledge plus visible, time-bound shelving.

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
- **Colour-only priority**: red/amber/blue badges fail for colour-blind
  operators and in greyscale high-performance mode. Pair every priority
  colour with a P1–P4 text badge and a non-colour cue (first-up tag,
  position, border weight).
- **Alarm flood by design**: no deadband and no persistence, so one
  borderline sensor raises fifty alarms an hour and the real one drowns.
  Measure alarms/operator/day against the targets above; fix at design
  time, not with a bigger banner.
- **Invisible shelving**: suppressing an alarm without a visible shelved
  state and expiry hides risk. Shelved alarms stay listed and counted
  separately from unacknowledged active alarms.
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

v0.1.6 adds ISA-18.2 alarm presentation: an always-visible banner for the
highest-priority unacknowledged alarm, P1–P4 text badges with consequence
and response deadline, first-up marking, visible 30-minute shelving, and
44 px touch targets on the main controls. v0.1.7 makes the banner sticky
(it stays at the viewport top while scrolling), gives shelving a real
expiry — the row shows a live countdown and the alarm returns automatically
after 30 minutes — and publishes the demo on GitHub Pages:
<https://zhenzk.github.io/industrial-agent-skills/>

For the full build sequence — 2.5D steps plus the seven-step Blender +
Three.js workflow for a real 3D dashboard — see
[`references/BUILD_STEPS.md`](references/BUILD_STEPS.md). Long reference
material lives under `references/` so this file stays short (progressive
disclosure: metadata, then instructions, then resources on demand).

v0.1.8 adds the alarm-vs-event rule above (ISA-18.2 / EEMUA 191: no
operator action needed → event in the log, not an alarm) and the AI
screen-editing workflow below.

When an AI agent edits a screen project, follow the dry-run workflow in
[`references/MCP_DRYRUN.md`](references/MCP_DRYRUN.md): read the current
screen, build a minimal candidate, dry-run it for a structured diff,
get human confirmation, apply, then read back and verify. Never write
a screen that has not passed a dry-run diff.

## Verification

- `index.html` was parsed with Python's `html.parser` (no unclosed tags, no
  malformed markup) — see `example/README.md`.
- The toggle logic was exercised headlessly with a DOM stub
  (`example/test-dom.js`, 63 assertions, all passed): valve open/closed with
  the intermediate state, conveyor run/stopped, mode switch, detail card
  open/close, alarm banner / priority ordering / first-up / shelving /
  acknowledge, link drop / stale, out-of-band colouring, and the 44 px
  touch-target rule.
- CI (`.github/workflows/ci.yml`) runs the same checks on every push, plus
  the other three skills' examples in mock mode, frontmatter validation,
  and `skills-ref validate` for all five skills (all pass).
  Visual rendering in a real browser was not checked here.
