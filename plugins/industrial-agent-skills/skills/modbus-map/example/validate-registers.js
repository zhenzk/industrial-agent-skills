#!/usr/bin/env node
'use strict';
// Validate a Modbus register map (see the modbus-map skill).
//
//   node validate-registers.js [file.json]
//   default file: registers.json in this folder
//
// Checks: required fields, known types, scale > 0, unit present (except bool),
// coils are bool, duplicate addresses, 32-bit values overlapping the next
// register, and the map header (addressBase, byteOrder, wordOrder).
// Exit 0 = valid, exit 1 = errors found.

const fs = require('fs');
const path = require('path');

const KNOWN_TYPES = ['holding_register', 'input_register', 'coil', 'discrete_input'];
const KNOWN_DTYPES = ['uint16', 'int16', 'uint32', 'int32', 'float32', 'bool'];
const TWO_WORD = ['uint32', 'int32', 'float32'];
const REQUIRED = ['address', 'name', 'type', 'dataType', 'unit', 'scale', 'access', 'description'];

const file = process.argv[2] || path.join(__dirname, 'registers.json');
let map;
try {
  map = JSON.parse(fs.readFileSync(file, 'utf8'));
} catch (e) {
  console.error('ERROR: cannot read/parse ' + file + ': ' + e.message);
  process.exit(1);
}

const errors = [];
const err = (msg) => { errors.push(msg); console.log('ERROR: ' + msg); };

// Header checks
if (map.addressBase !== 0 && map.addressBase !== 1) {
  err('addressBase must be 0 or 1 (got ' + JSON.stringify(map.addressBase) + ')');
}
if (typeof map.byteOrder !== 'string' || !map.byteOrder) err('byteOrder is missing');
if (typeof map.wordOrder !== 'string' || !map.wordOrder) err('wordOrder is missing');

const regs = Array.isArray(map.registers) ? map.registers : [];
if (regs.length === 0) err('no registers defined');

// Per-register checks
const seen = new Map(); // address -> name
for (const r of regs) {
  const label = (r && r.name) || ('address ' + (r && r.address));
  for (const f of REQUIRED) {
    if (r[f] === undefined || r[f] === null) err(label + ': missing field "' + f + '"');
  }
  if (typeof r.address !== 'number' || !Number.isInteger(r.address) || r.address < 0) {
    err(label + ': address must be a non-negative integer');
    continue;
  }
  if (seen.has(r.address)) {
    err('duplicate address ' + r.address + ' (' + seen.get(r.address) + ' and ' + r.name + ')');
  } else {
    seen.set(r.address, r.name);
  }
  if (!KNOWN_TYPES.includes(r.type)) err(label + ': unknown type "' + r.type + '"');
  if (!KNOWN_DTYPES.includes(r.dataType)) err(label + ': unknown dataType "' + r.dataType + '"');
  if (typeof r.scale !== 'number' || !Number.isFinite(r.scale) || r.scale <= 0) {
    err(label + ': scale must be a finite number > 0');
  }
  if (r.dataType !== 'bool' && (typeof r.unit !== 'string' || r.unit === '')) {
    err(label + ': unit is missing (every non-bool register needs a unit)');
  }
  if ((r.type === 'coil' || r.type === 'discrete_input') && r.dataType !== 'bool') {
    err(label + ': ' + r.type + ' must use dataType "bool"');
  }
}

// 32-bit overlap checks
for (const r of regs) {
  if (TWO_WORD.includes(r.dataType) && typeof r.address === 'number') {
    if (seen.has(r.address + 1)) {
      err(r.name + ': ' + r.dataType + ' at address ' + r.address +
        ' occupies registers ' + r.address + '-' + (r.address + 1) +
        ', but address ' + (r.address + 1) + ' (' + seen.get(r.address + 1) + ') is also listed');
    }
  }
}

if (errors.length === 0) {
  console.log('OK: ' + file + ' — ' + regs.length + ' register(s), all checks pass');
  process.exit(0);
}
console.log('FAIL: ' + file + ' — ' + errors.length + ' error(s)');
process.exit(1);
