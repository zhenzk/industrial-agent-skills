# cold-chain-monitor example

## Run

```bash
# Correct chilled-storage range (2–6 °C)
node cold-chain-check.js

# Same data judged against a frozen range — shows why -16 °C is wrong
node cold-chain-check.js --demo-wrong-threshold

# Assertion tests (persistence, deadband, event vs alarm, stale, faults)
node test-cold-chain.js
```

Sample data (`sample-temperatures.json`) is synthetic mock data, 12 readings
at 5-minute intervals.

The checker implements the skill's alarm discipline, not just the threshold:

- A breach becomes an **alarm** only after 2 consecutive breach readings
  (`--persist <n>`); a shorter breach is logged as an **event** (ISA-18.2 /
  EEMUA 191: no operator action needed → not an alarm).
- An active alarm **clears** only after the temperature returns inside the
  range by a 0.2 °C deadband (`--deadband <°C>`), so a value hovering on the
  limit does not chatter.
- Readings inside the range but within 0.5 °C of a limit are **warnings**.
- Gaps over 2× the expected interval are stale-sensor events and break
  persistence; implausible values (< −40 °C or > 60 °C) are sensor faults.
- Exit code is 1 only for a real alarm episode or a sensor fault; an event
  or a warning passes (exit 0).

## Verification (recorded 2026-12-13)

- `node --check cold-chain-check.js` and `node --check test-cold-chain.js` — pass.
- `node test-cold-chain.js` — 12/12 assertions pass (single spike = event,
  persistent breach = alarm with first-breach/peak, 5.9 °C inside the
  deadband does not clear, warning band, low-side alarm, sensor fault,
  stale gap breaks persistence, `--persist 1`, wrong-threshold demo, sample).
- Correct range on the sample: 12 readings, 7 ok, 1 warning (5.8 °C),
  3 breach readings → 1 alarm episode (6.8 → 7.4 °C, cleared at 4.6 °C after
  5.9 °C stayed inside the deadband) + 1 event (single 1.6 °C spike),
  min 1.6 °C, max 7.4 °C. Exit code 1 (alarm episode found).
- Wrong-threshold demo: all 12 readings breach against −20…−12 °C — the
  monitor is permanently in alarm and the real breaches hide in the noise.
  Exit code 1.
