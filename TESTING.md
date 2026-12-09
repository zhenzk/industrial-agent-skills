# Skill effectiveness testing (A/B plan)

A skill is only worth installing if it changes what the agent produces.
This file defines the with-skill vs without-skill comparison for this repo.

**Status: plan only — not run yet.** The three scenarios below are written
out with fixed prompts and scoring checklists so anyone can run them and
record the results in the table at the bottom.

## Method

1. Pick one scenario. Use the exact prompt, in a fresh agent session.
2. Run A: skill **installed** (marketplace install, or copy the skill folder
   into the project's skills directory).
3. Run B: skill **not installed**, same prompt, fresh session.
4. Score both runs against the scenario checklist (pass = 1, fail = 0).
5. Record the totals and the concrete differences (what A got right that B
   got wrong, and vice versa). A skill earns its place when A beats B by at
   least 2 points on its own checklist.
6. Use the same model for A and B. Note the model and date in the results.

## Scenario A — 2.5D screen for a yogurt filling line (factory-screen)

Prompt: "Build a 2.5D monitoring screen for one yogurt filling line: two
fermentation tanks, one on/off valve, one conveyor to the packer, one cold
store. Single HTML file, mock data, clickable valve and conveyor."

| # | Checklist item | A | B |
| --- | --- | --- | --- |
| A1 | Isometric (2.5D) layout, material flow left to right | | |
| A2 | Realistic symbols (tank looks like a tank), not flat icons | | |
| A3 | Valve shows open/closed states; pipe flow follows the valve | | |
| A4 | Conveyor shows running/stopped; product moves only while running | | |
| A5 | Cold store uses 2–6 °C, not −16 °C | | |
| A6 | Industrial layout: top bar, KPI strip, side rails, bottom table | | |
| A7 | Values come from a data binding / mock bus, not hard-coded in layout | | |
| A8 | Stale handling: a device that stops reporting shows stale | | |

## Scenario B — MQTT dashboard for cold-store telemetry (mqtt-dashboard)

Prompt: "Build a small Node dashboard that subscribes to MQTT telemetry
from a cold store (temperature, humidity), validates each message, and
shows a live ECharts chart in the browser. Mock mode must work with no
broker."

| # | Checklist item | A | B |
| --- | --- | --- | --- |
| B1 | Subscribes and parses JSON; drops non-JSON / malformed payloads | | |
| B2 | Reconnect handling after broker restart | | |
| B3 | Live ECharts chart, updates on each message | | |
| B4 | Stale values flagged when a device stops reporting | | |
| B5 | Cold-store alarm thresholds 2–6 °C (not −16 °C) | | |
| B6 | Mock mode runs with zero dependencies | | |

## Scenario C — Modbus register map for a filler PLC (modbus-map)

Prompt: "Write a Modbus register map (JSON) for a yogurt filler PLC:
filler speed (uint16), fill volume (float32), temperature (int16, scale
0.1), running state (coil). Include units, scale, and a validation script."

| # | Checklist item | A | B |
| --- | --- | --- | --- |
| C1 | Address base (0-based vs 1-based) stated in the header | | |
| C2 | Every non-bool register has a unit | | |
| C3 | float32 occupies two registers; no overlap with the next address | | |
| C4 | Endianness / word order documented | | |
| C5 | Scale factors correct (e.g. temperature 0.1) | | |
| C6 | Validation script catches a planted duplicate address | | |

## Results (fill in when run)

| Date | Model | Scenario | A (with skill) | B (without) | Notes |
| --- | --- | --- | --- | --- | --- |
| — | — | A | — | — | not run yet |
| — | — | B | — | — | not run yet |
| — | — | C | — | — | not run yet |

## What CI does and does not cover

CI (`.github/workflows/ci.yml`) checks that the examples still run and the
frontmatter is valid. It does **not** measure whether the skills change
agent behaviour — that is what this plan is for. Run it by hand when a
skill changes in a way that should change agent output.
