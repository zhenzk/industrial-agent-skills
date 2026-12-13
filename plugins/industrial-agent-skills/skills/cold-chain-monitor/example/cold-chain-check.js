#!/usr/bin/env node
'use strict';
// Cold-chain threshold check for the cold-chain-monitor skill.
//
//   node cold-chain-check.js [--demo-wrong-threshold] [--file <json>]
//                            [--persist <n>] [--deadband <°C>]
//
// Chilled storage is 2–6 °C (not -16 °C). A breach becomes an ALARM only
// after --persist consecutive breach readings (default 2): a single spike
// (door opening, defrost) is logged as an EVENT, not an alarm — ISA-18.2 /
// EEMUA 191: if nobody needs to act, it is not an alarm. An active alarm
// clears only after the temperature returns inside the range by the
// deadband (default 0.2 °C), so a value hovering on the limit does not
// chatter alarm/clear/alarm. Readings inside the range but within 0.5 °C
// of a limit are warnings, so drift is visible before it breaches.
// The --demo-wrong-threshold flag judges the same data against a frozen
// range (-20..-12 °C) to show why a -16 °C threshold is wrong for chilled
// storage. Sample data is synthetic mock data, labelled as such.

const fs = require('fs');
const path = require('path');

const LOW = 2, HIGH = 6;                 // chilled storage, °C (correct)
const WRONG_LOW = -20, WRONG_HIGH = -12; // frozen range (wrong for chilled)
const WARN_MARGIN = 0.5;                 // °C inside a limit = warning band
const PHYSICAL_MIN = -40, PHYSICAL_MAX = 60; // outside = sensor fault

function parseArgs(argv) {
  const args = {
    wrong: false,
    file: path.join(__dirname, 'sample-temperatures.json'),
    persist: 2,
    deadband: 0.2,
  };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === '--demo-wrong-threshold') args.wrong = true;
    else if (argv[i] === '--file') args.file = argv[++i];
    else if (argv[i] === '--persist') args.persist = Number(argv[++i]);
    else if (argv[i] === '--deadband') args.deadband = Number(argv[++i]);
    else if (argv[i] === '--help' || argv[i] === '-h') {
      console.log('Usage: node cold-chain-check.js [--demo-wrong-threshold] [--file <json>] [--persist <n>] [--deadband <°C>]');
      process.exit(0);
    } else { console.error('unknown argument: ' + argv[i]); process.exit(2); }
  }
  if (!Number.isInteger(args.persist) || args.persist < 1) {
    console.error('--persist must be a positive integer'); process.exit(2);
  }
  if (!Number.isFinite(args.deadband) || args.deadband < 0) {
    console.error('--deadband must be a non-negative number'); process.exit(2);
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
  (args.wrong ? '  [WRONG frozen range applied to chilled storage]' : '  [chilled storage]') +
  '  persist: ' + args.persist + ' reading(s)  deadband: ' + args.deadband + ' °C');

const readings = data.readings || [];
const intervalMs = Number(data.intervalMinutes) > 0 ? Number(data.intervalMinutes) * 60000 : null;
let ok = 0, warn = 0, breachReadings = 0, alarmEpisodes = 0, events = 0, invalid = 0;
let maxTemp = -Infinity, minTemp = Infinity;
let candidate = null; // breach run not yet persisted: {side, count, firstTs, peak}
let active = null;    // alarm episode: {side, firstTs, peak, current}
let prevTs = null;

function flushCandidateAsEvent() {
  if (!candidate) return;
  events++;
  console.log('  [event] breach from ' + candidate.firstTs + ' (' + candidate.count +
    ' reading(s), peak ' + candidate.peak + ' °C) did not persist ' + args.persist +
    ' reading(s) — logged as event, not alarm');
  candidate = null;
}

for (const r of readings) {
  const t = r.tempC;
  const tsMs = Date.parse(r.ts);
  if (intervalMs && prevTs !== null && Number.isFinite(tsMs) && tsMs - prevTs > 2 * intervalMs) {
    events++;
    console.log('  [event] stale sensor: gap before ' + r.ts + ' exceeds 2x the expected interval');
    flushCandidateAsEvent(); // persistence cannot be proven across a gap
  }
  if (Number.isFinite(tsMs)) prevTs = tsMs;

  if (typeof t !== 'number' || !Number.isFinite(t) || t < PHYSICAL_MIN || t > PHYSICAL_MAX) {
    console.log('  [invalid] ' + r.ts + ' temp=' + JSON.stringify(t) +
      ' (not a plausible fridge reading — sensor fault)');
    invalid++;
    flushCandidateAsEvent();
    continue;
  }
  if (t > maxTemp) maxTemp = t;
  if (t < minTemp) minTemp = t;
  const side = t > high ? 'high' : (t < low ? 'low' : null);

  if (active) {
    active.current = t;
    if (active.side === 'high') active.peak = Math.max(active.peak, t);
    else active.peak = Math.min(active.peak, t);
    const cleared = active.side === 'high' ? t <= high - args.deadband : t >= low + args.deadband;
    if (cleared) {
      console.log('  [clear] ' + r.ts + ' ' + t + ' °C — alarm cleared (first breach ' +
        active.firstTs + ', peak ' + active.peak + ' °C)');
      active = null;
      ok++;
    } else {
      if (side) breachReadings++;
      console.log('  [ALARM] ' + r.ts + ' ' + t + ' °C — alarm active since ' + active.firstTs +
        ', peak ' + active.peak + ' °C' + (side ? '' : ' (inside range but within deadband, not cleared)'));
    }
    continue;
  }

  if (side) {
    breachReadings++;
    if (candidate && candidate.side !== side) flushCandidateAsEvent();
    if (!candidate) candidate = { side, count: 0, firstTs: r.ts, peak: t };
    candidate.count++;
    candidate.peak = side === 'high' ? Math.max(candidate.peak, t) : Math.min(candidate.peak, t);
    if (candidate.count >= args.persist) {
      active = { side, firstTs: candidate.firstTs, peak: candidate.peak, current: t };
      candidate = null;
      alarmEpisodes++;
      console.log('  [ALARM] ' + r.ts + ' ' + t + ' °C — ' +
        (side === 'high' ? 'above ' + high : 'below ' + low) + ' °C for ' + args.persist +
        ' consecutive reading(s), first breach ' + active.firstTs + ', peak ' + active.peak + ' °C');
    } else {
      console.log('  [breach] ' + r.ts + ' ' + t + ' °C — ' +
        (side === 'high' ? 'above ' + high : 'below ' + low) + ' °C (' + candidate.count + '/' +
        args.persist + ' toward alarm)');
    }
  } else {
    flushCandidateAsEvent();
    if (t > high - WARN_MARGIN || t < low + WARN_MARGIN) {
      console.log('  [warn]  ' + r.ts + ' ' + t + ' °C — inside range, within ' + WARN_MARGIN + ' °C of a limit');
      warn++;
    } else {
      console.log('  [ok]    ' + r.ts + ' ' + t + ' °C');
      ok++;
    }
  }
}
flushCandidateAsEvent();
if (active) {
  console.log('  [ALARM] still active at end of data (first breach ' + active.firstTs +
    ', peak ' + active.peak + ' °C, current ' + active.current + ' °C)');
}

console.log('summary: ' + readings.length + ' readings, ' + ok + ' ok, ' + warn + ' warning, ' +
  breachReadings + ' breach reading(s), ' + alarmEpisodes + ' alarm episode(s), ' +
  events + ' event(s), ' + invalid + ' invalid, min ' + minTemp + ' °C, max ' + maxTemp + ' °C');
if (args.wrong) {
  console.log('NOTE: with the frozen range, all ' + readings.length + ' readings breach — the');
  console.log('monitor is permanently in alarm, so operators learn to ignore it, and the real');
  console.log('breaches (6.8, 7.4, 1.6 °C) are invisible in the noise.');
  console.log('The other common variant is worse: an alarm that only fires when');
  console.log('temp < -16 °C (a too-cold alarm copied from a freezer). Then a fridge');
  console.log('warming to 12 °C raises no alarm at all while the product spoils.');
  console.log('Either way the monitor is useless. Chilled storage must use 2–6 °C, not -16 °C.');
}
// Exit 1 only for a real alarm episode or a sensor fault. A short breach
// logged as an event, or a warning-band drift, does not fail the check.
process.exit(alarmEpisodes > 0 || invalid > 0 ? 1 : 0);
