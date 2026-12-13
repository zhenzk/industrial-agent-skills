#!/usr/bin/env node
'use strict';
// Headless tests for cold-chain-check.js: persistence (spike = event, not
// alarm), deadband clearing, warning band, stale-gap and sensor-fault
// handling, and the wrong-threshold demo. All data is synthetic mock data.
const { spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const script = path.join(__dirname, 'cold-chain-check.js');
let passed = 0, failed = 0;
function check(name, cond, detail) {
  if (cond) { passed++; console.log('  ok - ' + name); }
  else { failed++; console.log('  FAIL - ' + name + (detail ? '\n' + detail : '')); }
}
function run(temps, extraArgs, intervalMinutes) {
  const file = path.join(os.tmpdir(), 'cold-chain-test-' + process.pid + '.json');
  const readings = temps.map((t, i) => ({
    tempC: t,
    ts: new Date(Date.UTC(2026, 11, 13, 10, i * (intervalMinutes || 5))).toISOString(),
  }));
  fs.writeFileSync(file, JSON.stringify({
    _note: 'Mock data — synthetic, for tests only.',
    sensor: 'test-sensor', unit: '°C',
    intervalMinutes: intervalMinutes || 5, readings,
  }));
  const r = spawnSync(process.execPath, [script, '--file', file].concat(extraArgs || []),
    { encoding: 'utf8' });
  fs.unlinkSync(file);
  return { code: r.status, out: r.stdout + r.stderr };
}

// 1. Single spike (door opening): event, no alarm, exit 0.
let r = run([4.0, 6.8, 4.2]);
check('single spike is an event, not an alarm', r.code === 0 &&
  r.out.includes('0 alarm episode(s)') && r.out.includes('1 event(s)'), r.out);

// 2. Persistent breach alarms; deadband keeps it active at 5.9, clears at 5.7.
r = run([4.0, 6.8, 7.4, 5.9, 5.7, 4.0]);
check('persistent breach = 1 alarm episode, exit 1', r.code === 1 &&
  r.out.includes('1 alarm episode(s)'), r.out);
check('5.9 °C inside deadband does not clear', r.out.includes('within deadband, not cleared'), r.out);
check('alarm reports first breach and peak', r.out.includes('peak 7.4'), r.out);
check('clears once back inside by the deadband', r.out.includes('[clear]'), r.out);

// 3. Warning band: 5.8 °C warns but does not alarm or fail.
r = run([4.0, 5.8, 4.0]);
check('warning band warns without alarming', r.code === 0 &&
  r.out.includes('[warn]') && r.out.includes('1 warning'), r.out);

// 4. Low-side persistent breach alarms too (2–6 °C is a range, not a ceiling).
r = run([4.0, 1.6, 1.4, 4.0]);
check('persistent low breach alarms', r.code === 1 &&
  r.out.includes('1 alarm episode(s)') && r.out.includes('below 2'), r.out);

// 5. Sensor fault (implausible value) fails and breaks persistence.
r = run([6.8, 999, 6.9, 4.0]);
check('implausible reading is a sensor fault, exit 1', r.code === 1 &&
  r.out.includes('[invalid]') && r.out.includes('0 alarm episode(s)'), r.out);

// 6. Stale gap breaks persistence: two breaches an hour apart are events.
const file = path.join(os.tmpdir(), 'cold-chain-test-stale-' + process.pid + '.json');
fs.writeFileSync(file, JSON.stringify({
  _note: 'Mock data — synthetic, for tests only.', sensor: 'test-sensor',
  unit: '°C', intervalMinutes: 5,
  readings: [
    { tempC: 6.8, ts: '2026-12-13T10:00:00Z' },
    { tempC: 6.9, ts: '2026-12-13T11:00:00Z' },
    { tempC: 4.0, ts: '2026-12-13T11:05:00Z' },
  ],
}));
const stale = spawnSync(process.execPath, [script, '--file', file], { encoding: 'utf8' });
fs.unlinkSync(file);
check('stale gap is an event and breaks persistence', stale.status === 0 &&
  stale.stdout.includes('stale sensor') && stale.stdout.includes('0 alarm episode(s)'),
  stale.stdout);

// 7. --persist 1 restores instant alarming for sites that want it.
r = run([4.0, 6.8, 4.0], ['--persist', '1']);
check('--persist 1 alarms on the first breach', r.code === 1 &&
  r.out.includes('1 alarm episode(s)'), r.out);

// 8. Wrong-threshold demo on the bundled sample: everything breaches.
const wrong = spawnSync(process.execPath, [script, '--demo-wrong-threshold'], { encoding: 'utf8' });
check('wrong frozen range: all 12 sample readings breach', wrong.status === 1 &&
  wrong.stdout.includes('12 breach reading(s)') &&
  wrong.stdout.includes('must use 2–6 °C, not -16 °C'), wrong.stdout);

// 9. Bundled sample, correct range: 3 breach readings, 1 alarm, 1 event.
const sample = spawnSync(process.execPath, [script], { encoding: 'utf8' });
check('sample: 3 breach readings, 1 alarm episode, 1 event', sample.status === 1 &&
  sample.stdout.includes('3 breach reading(s)') &&
  sample.stdout.includes('1 alarm episode(s)') &&
  sample.stdout.includes('1 event(s)'), sample.stdout);

console.log(passed + '/' + (passed + failed) + ' cold-chain assertions passed');
process.exit(failed ? 1 : 0);
