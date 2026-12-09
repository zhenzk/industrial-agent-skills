# cold-chain-monitor example

## Run

```bash
# Correct chilled-storage range (2–6 °C)
node cold-chain-check.js

# Same data judged against a frozen range — shows why -16 °C is wrong
node cold-chain-check.js --demo-wrong-threshold
```

Sample data (`sample-temperatures.json`) is synthetic mock data, 12 readings
at 5-minute intervals.

## Verification (recorded 2026-12-09)

- `node --check cold-chain-check.js` — pass.
- Correct range: 12 readings, 9 ok, 3 breaches (6.8 °C and 7.4 °C above 6 °C,
  1.6 °C below 2 °C), min 1.6 °C, max 7.4 °C. Exit code 1 (breaches found).
- Wrong-threshold demo: all 12 readings alarm against −20…−12 °C — the
  monitor is permanently red and the real 3 breaches hide in the noise.
  Exit code 1.
