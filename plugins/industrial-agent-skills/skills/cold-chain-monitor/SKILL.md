---
name: cold-chain-monitor
description: Cold-chain monitoring rules — refrigerated storage is 2–6 °C, threshold alarms, trend summaries, and data validation for temperature telemetry. Use when the user asks for cold storage monitoring, temperature alarms, cold-chain dashboards, or when a temperature threshold looks wrong.
---

# cold-chain-monitor

## When to use

- The user wants to monitor refrigerated storage, cold rooms, or chilled transport.
- The user asks for temperature alarms, threshold rules, or trend summaries.
- Any temperature threshold in the code looks suspicious — check it against this skill first.

## The one rule that matters most

**Refrigerated (chilled) storage is 2–6 °C. It is NOT −16 °C.**

−16 °C (or −18 °C) is frozen storage. This is the single most common mistake in
cold-chain code, and it is dangerous in the quiet way: with a −16 °C threshold,
a fridge that has warmed to 12 °C — warm enough to spoil product — raises no
alarm at all, because 12 °C is still "above" the frozen threshold. The monitor
looks green while the product is ruined.

- Chilled / refrigerated: **2–6 °C** (e.g. yogurt cold storage).
- Frozen: **−18 °C or below** (different equipment, different product).
- If the product is chilled and the code says −16 °C, the code is wrong. Fix the
  threshold, not the data. It fails in one of two ways, both bad:
  - A freezer-style "too warm" alarm (`temp > −16 °C`): every normal chilled
    reading alarms, the monitor is permanently red, operators learn to ignore
    it, and a real breach hides in the noise.
  - A "too cold" alarm (`temp < −16 °C`) copied from a freezer: a fridge that
    has warmed to 12 °C — warm enough to spoil product — raises no alarm at all.

## Threshold and alarm rules

- **Alarm when `temp > 6 °C` or `temp < 2 °C`** for chilled storage.
- Use a persistence rule: alarm only if the breach lasts longer than N minutes
  (e.g. 5 min) or N consecutive readings — a single spike from a door opening
  is not an alarm. Log it as an **event** instead (ISA-18.2 / EEMUA 191: if
  nobody needs to act, it is not an alarm). Events stay in the log for trend
  review; only breaches that need a human response become alarms with a
  priority and a response deadline. Do not promote door-opening spikes,
  defrost cycles or sensor dropouts into the alarm list — that is how
  operators learn to ignore the list.
- Add a warning band just inside the limits (e.g. warn at > 5.5 °C) so operators
  see drift before it becomes an alarm.
- Add a deadband on clearing (e.g. a high alarm raised above 6 °C clears at
  5.8 °C): a value hovering on the limit must not chatter alarm/clear/alarm.
  Deadband plus the persistence (on-delay) rule above are the two design-time
  tools that keep one borderline sensor from flooding the alarm list.
- Every alarm carries: sensor id, first-breach time, peak value, current value.
- Alarms clear only when the temperature is back inside the range (by the
  deadband), not when someone clicks "acknowledge".

## Trend summary

- Report per sensor, per hour: min / max / mean, minutes out of range.
- A slow climb (e.g. +0.3 °C per hour for 3 hours) is worth a warning even
  before any limit is crossed — it usually means a failing compressor or a
  door left ajar.
- Never average away a breach: a day with a 2-hour excursion at 10 °C is not
  "average 4.5 °C, all fine".

## Data validation

- Reject non-numeric, `NaN`, and out-of-physical-range readings (e.g. < −40 °C
  or > 60 °C for a fridge sensor) as sensor faults, not as temperatures.
- Flag stale sensors: no reading for 2× the expected interval = "stale", not
  "still 4.0 °C".
- Record the sensor's unit explicitly (°C). A reading of 39 with no unit is
  meaningless — 39 °F is 3.9 °C (fine); 39 °C is a disaster.

## Example

`example/cold-chain-check.js` with `example/sample-temperatures.json`
(synthetic mock data, labelled as mock):

```bash
node example/cold-chain-check.js
# shows per-reading status and a summary of breaches

node example/cold-chain-check.js --demo-wrong-threshold
# same data judged against a frozen -20..-12 °C range: every reading
# breaches, demonstrating why -16 °C is wrong for chilled storage

node example/test-cold-chain.js
# 12 assertions: spike = event not alarm, persistence, deadband clearing,
# warning band, stale gap, sensor fault, wrong-threshold demo
```

The checker implements the rules above, not just the threshold: a breach
alarms only after 2 consecutive breach readings (`--persist <n>` to change),
a shorter breach is logged as an event, clearing needs the 0.2 °C deadband
(`--deadband <°C>`), readings within 0.5 °C of a limit warn, and stale gaps
or implausible values are reported as sensor problems. Exit code is 1 only
for a real alarm episode or a sensor fault — an event or a warning passes.

## Verification

- `node --check example/cold-chain-check.js` passes.
- The script was run on the sample data: 3 breach readings become 1 alarm
  episode (6.8 → 7.4 °C persisted, cleared after returning inside the
  deadband) plus 1 event (the single 1.6 °C spike) — see `example/README.md`.
- `example/test-cold-chain.js` passes 12/12 assertions (persistence,
  deadband, warning band, stale gap, sensor fault, `--persist 1`).
- The wrong-threshold demo was run: all 12 readings breach against the
  frozen range (permanently in alarm), hiding the real breaches.
