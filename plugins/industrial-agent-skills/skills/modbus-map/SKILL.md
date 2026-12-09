---
name: modbus-map
description: Write and validate Modbus register maps — documenting addresses, types, units and scale, reading holding registers, and avoiding endianness and 0-based vs 1-based address traps. Use when the user asks for a Modbus register table, PLC data mapping, Modbus TCP/RTU reads, or when Modbus values look wrong.
---

# modbus-map

## When to use

- The user needs a register table for a PLC, sensor, or drive.
- The user asks to read values over Modbus TCP or RTU.
- Modbus values look wrong (doubled, swapped, off by a factor of 10, or read
  from the wrong register) — check this skill before blaming the device.

## How to document a register

Every register entry must have all of these fields — a table without units and
scale is a bug waiting to happen:

| Field | Meaning | Example |
| --- | --- | --- |
| `address` | Register address, with the base stated | `0` (0-based) |
| `name` | Stable machine-readable name | `line_temp` |
| `type` | `holding_register`, `input_register`, `coil`, `discrete_input` | `holding_register` |
| `dataType` | `uint16`, `int16`, `uint32`, `float32`, `bool` | `int16` |
| `unit` | Physical unit, never empty | `°C` |
| `scale` | Multiply raw value by this to get engineering units | `0.1` |
| `access` | `read` / `read-write` | `read` |
| `description` | What it measures, in plain words | `Line temperature, 0.1 °C per count` |

And the map header must state: `addressBase` (0 or 1), `byteOrder`
(`big-endian` / `little-endian`), `wordOrder` for 32-bit values
(`high-word-first` / `low-word-first`).

## Reading holding registers

- Read `float32` and `uint32` as **two** consecutive 16-bit registers; the second
  register belongs to the same value and must not be listed as a separate register.
- Apply `scale` after combining words: `value = raw * scale`.
- Read in batches (one request per contiguous block), not one request per register.
- On read error, keep the last good value but mark it stale — never silently
  serve a zero as if it were measured.

## Common pitfalls

- **0-based vs 1-based addresses**: Modbus protocol addresses are 0-based;
  many vendor documents list them 1-based (40001 = protocol address 0).
  Always state the base in the map, and convert once, at the boundary.
- **Endianness**: a `float32` read with the wrong word order gives a plausible
  but completely wrong number. If a value looks like garbage while neighbours
  are fine, swap the word order first.
- **Missing scale**: a raw `412` with scale `0.1` is 41.2 °C; without the scale
  the dashboard shows 412 °C. Always document scale, even when it is `1`.
- **Overlapping 32-bit values**: listing the second word of a `float32` as its
  own register corrupts both readings.
- **Coils are not registers**: `coil` / `discrete_input` are single bits, not
  16-bit values; do not apply scale or word order to them.

## Example

`example/registers.json` — a valid register map template.
`example/registers-bad.json` — the same style of map with three deliberate
mistakes (duplicate address, overlapping float32, missing unit).
`example/validate-registers.js` — checks a map and reports every problem:

```bash
node example/validate-registers.js example/registers.json
# expected: all checks pass

node example/validate-registers.js example/registers-bad.json
# expected: 3 errors reported, exit code 1
```

## Verification

- `node --check example/validate-registers.js` passes.
- The validator was run on both files: the good map passes, the bad map fails
  with exactly the 3 planted errors (see `example/README.md`).
