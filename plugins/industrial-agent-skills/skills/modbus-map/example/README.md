# modbus-map example

## Run

```bash
# Valid register map template — should pass
node validate-registers.js
node validate-registers.js registers.json

# Map with three deliberate mistakes — should fail with exactly 3 errors
node validate-registers.js registers-bad.json
```

## Verification (recorded 2026-12-09)

- `node --check validate-registers.js` — pass.
- `registers.json` — OK, 5 registers, all checks pass, exit 0.
- `registers-bad.json` — FAIL with exactly 3 errors, exit 1:
  1. duplicate address 0 (`line_temp` and `line_temp_copy`)
  2. `total_flow` float32 at address 2 overlaps register 3 (`flow_word2`)
  3. `mystery_value` at address 5 has no unit
