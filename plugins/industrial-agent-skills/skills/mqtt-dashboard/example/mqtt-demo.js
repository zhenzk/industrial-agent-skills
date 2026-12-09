#!/usr/bin/env node
'use strict';
// MQTT real-time telemetry demo for the mqtt-dashboard skill.
//
//   node mqtt-demo.js                                  mock mode (default, no broker, no deps)
//   node mqtt-demo.js --mock --count 10
//   node mqtt-demo.js --broker mqtt://test.mosquitto.org:1883 --count 5
//
// Live mode needs the mqtt package: run `npm install` in this folder first.
// It publishes synthetic readings and subscribes to the same topic, so the
// demo is self-contained. Mock data is synthetic and labelled as such.

const DEFAULT_TOPIC = 'factory/demo/telemetry';

function printHelp() {
  console.log('Usage: node mqtt-demo.js [--mock] [--broker <url>] [--topic <t>] [--count <n>]');
  console.log('  --mock    run in mock mode (no broker, no dependencies)');
  console.log('  --broker  MQTT broker URL, e.g. mqtt://test.mosquitto.org:1883');
  console.log('  --topic   topic to publish/subscribe (default: ' + DEFAULT_TOPIC + ')');
  console.log('  --count   number of readings (default: 5)');
}

function parseArgs(argv) {
  const args = { mock: false, broker: null, topic: DEFAULT_TOPIC, count: 5 };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--mock') args.mock = true;
    else if (a === '--broker') args.broker = argv[++i];
    else if (a === '--topic') args.topic = argv[++i];
    else if (a === '--count') args.count = Math.max(1, parseInt(argv[++i], 10) || 5);
    else if (a === '--help' || a === '-h') { printHelp(); process.exit(0); }
    else { console.error('unknown argument: ' + a); printHelp(); process.exit(2); }
  }
  if (!args.broker) args.mock = true; // no broker given -> mock mode
  return args;
}

// Deterministic pseudo-random generator so mock output is reproducible.
function seededRandom(seed) {
  let s = seed >>> 0;
  return function () {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function makeReading(i, rand) {
  // Synthetic cold-store telemetry (mock data, not real measurements).
  const temp = Math.round((4.2 + (rand() - 0.5) * 1.2) * 10) / 10;
  const humidity = Math.round(55 + (rand() - 0.5) * 10);
  return {
    deviceId: 'cold-store-1',
    temperature: temp,
    humidity: humidity,
    ts: new Date(Date.UTC(2026, 11, 9, 10, i * 5, 0)).toISOString(),
    mock: true,
  };
}

// The same validation the skill prescribes: never trust the payload.
function handleReading(raw, topic) {
  let msg;
  try {
    msg = JSON.parse(raw.toString());
  } catch (e) {
    console.log('[drop] non-JSON payload on ' + topic);
    return false;
  }
  if (typeof msg.deviceId !== 'string' ||
      typeof msg.temperature !== 'number' || !Number.isFinite(msg.temperature) ||
      typeof msg.humidity !== 'number' || !Number.isFinite(msg.humidity)) {
    console.log('[drop] bad reading (missing numeric fields): ' + JSON.stringify(msg));
    return false;
  }
  console.log('[ok] ' + msg.deviceId + ' temp=' + msg.temperature + ' °C humidity=' +
    msg.humidity + '% ts=' + msg.ts + (msg.mock ? ' (mock)' : ''));
  return true;
}

function runMock(count) {
  console.log('mock mode: no broker, ' + count + ' synthetic readings');
  const rand = seededRandom(42);
  let ok = 0;
  for (let i = 0; i < count; i++) {
    if (handleReading(JSON.stringify(makeReading(i, rand)), DEFAULT_TOPIC)) ok++;
  }
  console.log('done: ' + ok + '/' + count + ' readings valid');
  process.exit(ok === count ? 0 : 1);
}

function runLive(broker, topic, count) {
  let mqtt;
  try {
    mqtt = require('mqtt');
  } catch (e) {
    console.error('the mqtt package is not installed. Run `npm install` in this folder first.');
    process.exit(1);
  }
  console.log('live mode: connecting to ' + broker + ' ...');
  const client = mqtt.connect(broker, {
    clientId: 'mqtt-demo-' + Math.random().toString(16).slice(2, 8),
    clean: true,
    reconnectPeriod: 5000,
    connectTimeout: 8000,
    will: { topic: topic + '/status', payload: 'offline', retain: true },
  });

  const timer = setTimeout(() => {
    console.error('timed out waiting for ' + count + ' readings');
    client.end(true);
    process.exit(1);
  }, 15000);

  let received = 0;
  client.on('connect', () => {
    console.log('connected, subscribing to ' + topic);
    client.subscribe(topic, { qos: 1 }, (err) => {
      if (err) { console.error('subscribe failed: ' + err.message); process.exit(1); }
      const rand = seededRandom(42);
      for (let i = 0; i < count; i++) {
        client.publish(topic, JSON.stringify(makeReading(i, rand)), { qos: 1 });
      }
    });
  });
  client.on('message', (t, payload) => {
    if (handleReading(payload, t)) received++;
    if (received >= count) {
      clearTimeout(timer);
      console.log('done: ' + received + '/' + count + ' readings valid');
      client.end(false, () => process.exit(0));
    }
  });
  client.on('error', (err) => {
    clearTimeout(timer);
    console.error('mqtt error: ' + err.message);
    process.exit(1);
  });
}

const args = parseArgs(process.argv);
if (args.mock) runMock(args.count);
else runLive(args.broker, args.topic, args.count);
