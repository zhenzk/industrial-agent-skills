#!/usr/bin/env node
'use strict';
// Cold-chain threshold check for the cold-chain-monitor skill.
//
//   node cold-chain-check.js [--demo-wrong-threshold] [--file sample-temperatures.json]
//
// Chilled storage alarms at > 6 °C or < 2 °C. The --demo-wrong-threshold flag
// judges the same data against a frozen range (-20..-12 °C) to show why a
// -16 °C threshold is wrong for chilled storage: it raises zero alarms while
// product spoils. Sample data is synthetic mock data, labelled as such.

const fs = require('fs');
const path = require('path');

const LOW = 2, HIGH = 6;                 // chilled storage, °C (correct)
const WRONG_LOW = -20, WRONG_HIGH = -12; // frozen range (wrong for chilled)

function parseArgs(argv) {
  const args = { wrong: false, file: path.join(__dirname, 'sample-temperatures.json') };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === '--demo-wrong-threshold') args.wrong = true;
    else if (argv[i] === '--file') args.file = argv[++i];
    else if (argv[i] === '--help' || argv[i] === '-h') {
      console.log('Usage: node cold-chain-check.js [--demo-wrong-threshold] [--file <json>]');
      process.exit(0);
    } else { console.error('unknown argument: ' + argv[i]); process.exit(2); }
  }
  return args;
}

const args = parseArgs(process.argv);
const low = args.wrong ? WRONG_LOW : LOW;
const high = args.wrong ? WRONG_HIGH : HIGH;

let data;
try {
  data = JSON.parse(fs.readFileSync(args.file, 'utf8'));
} catch (e) {
  console.error('cannot read ' + args.file + ': ' + e.message);
  process.exit(1);
}

console.log('cold-chain check: ' + (data._note || ''));
console.log('sensor: ' + (data.sensor || 'unknown') + '  range: ' + low + ' to ' + high + ' °C' +
  (args.wrong ? '  [WRONG frozen range applied to chilled storage]' : '  [chilled storage]'));

const readings = data.readings || [];
let ok = 0, breach = 0, invalid = 0, maxTemp = -Infinity, minTemp = Infinity;
for (const r of readings) {
  const t = r.tempC;
  if (typeof t !== 'number' || !Number.isFinite(t)) {
    console.log('  [invalid] ' + r.ts + ' temp=' + JSON.stringify(t) + ' (not a number — sensor fault)');
    invalid++;
    continue;
  }
  if (t > maxTemp) maxTemp = t;
  if (t < minTemp) minTemp = t;
  if (t > high) { console.log('  [ALARM] ' + r.ts + ' ' + t + ' °C — above ' + high + ' °C'); breach++; }
  else if (t < low) { console.log('  [ALARM] ' + r.ts + ' ' + t + ' °C — below ' + low + ' °C'); breach++; }
  else { console.log('  [ok]    ' + r.ts + ' ' + t + ' °C'); ok++; }
}

console.log('summary: ' + readings.length + ' readings, ' + ok + ' ok, ' +
  breach + ' breach(es), ' + invalid + ' invalid, min ' + minTemp + ' °C, max ' + maxTemp + ' °C');
if (args.wrong) {
  console.log('NOTE: with the frozen range, all ' + readings.length + ' readings alarm — the');
  console.log('monitor is permanently red, so operators learn to ignore it, and the real');
  console.log('3 breaches (6.8, 7.4, 1.6 °C) are invisible in the noise.');
  console.log('The other common variant is worse: an alarm that only fires when');
  console.log('temp < -16 °C (a too-cold alarm copied from a freezer). Then a fridge');
  console.log('warming to 12 °C raises no alarm at all while the product spoils.');
  console.log('Either way the monitor is useless. Chilled storage must use 2–6 °C, not -16 °C.');
}
process.exit(breach > 0 || invalid > 0 ? 1 : 0);
