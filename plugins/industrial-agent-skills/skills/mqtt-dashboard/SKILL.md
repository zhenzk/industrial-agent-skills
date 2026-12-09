---
name: mqtt-dashboard
description: Build MQTT real-time dashboards — broker connection, topic subscription, JSON payload parsing, reconnect handling, ECharts live charts, and WebSocket push to the browser. Use when the user asks for live IoT telemetry UI, MQTT data display, real-time charts, or a factory monitoring dashboard.
---

# mqtt-dashboard

## When to use

- The user wants a live dashboard fed by MQTT (factory telemetry, sensor data, device status).
- The user asks to subscribe to a topic, parse device messages, or show real-time charts.
- The user reports dropped messages, stale values, or a dashboard that freezes when the broker restarts.

## Prerequisites

- Node.js 18+ for the example. The `mqtt` npm package for a live broker; mock mode needs no dependencies.
- A broker URL. For demos use the public test broker `mqtt://test.mosquitto.org:1883` (no account needed) — never point a demo at a production broker.

## Steps

### 1. Connect with a fixed client id and a Last Will

```js
const client = mqtt.connect('mqtt://test.mosquitto.org:1883', {
  clientId: 'dashboard-' + Math.random().toString(16).slice(2, 8),
  clean: true,
  reconnectPeriod: 5000,          // auto-reconnect every 5 s
  will: { topic: 'factory/demo/status', payload: 'offline', retain: true },
});
```

- Always set `reconnectPeriod`. Without it, one broker restart kills the dashboard silently.
- Always set a Last Will (`will`) so other clients can see this client went offline.
- Use a unique `clientId` per instance; two clients with the same id kick each other off.

### 2. Subscribe after `connect`, re-subscribe on `reconnect`

Subscriptions do not survive a reconnect with `clean: true`. Subscribe inside the
`connect` handler (which fires on every reconnect), not once at startup:

```js
client.on('connect', () => {
  client.subscribe('factory/demo/telemetry', { qos: 1 }, (err) => {
    if (err) console.error('subscribe failed:', err.message);
  });
});
```

### 3. Parse defensively — never trust the payload

```js
client.on('message', (topic, payload) => {
  let msg;
  try {
    msg = JSON.parse(payload.toString());
  } catch {
    console.warn('non-JSON payload on', topic);
    return; // drop it, never crash the dashboard
  }
  if (typeof msg.temperature !== 'number' || !Number.isFinite(msg.temperature)) {
    console.warn('bad reading, missing numeric temperature:', msg);
    return;
  }
  // msg is now safe: { deviceId, temperature, humidity, ts }
  pushToBrowser(msg);
});
```

- One malformed message must never crash the dashboard or blank the chart.
- Validate every field you display; reject, don't coerce, non-numeric values.

### 4. Push to the browser over WebSocket, throttle the chart

- Keep one WebSocket per browser client; broadcast each validated reading.
- Throttle chart updates to ~1 update per second per series. MQTT can deliver
  10+ messages per second; redrawing ECharts on every message janks the page.
- Show the last-seen timestamp and a stale-data badge if no message arrives
  for 2× the expected interval.

### 5. ECharts live chart (paste-ready pattern)

```js
// Keep a sliding window; never let the series grow forever.
const MAX_POINTS = 120;
series.push([msg.ts, msg.temperature]);
if (series.length > MAX_POINTS) series.shift();
chart.setOption({ series: [{ data: series }] });
```

## Common pitfalls

- **No reconnect handling**: dashboard works until the first broker restart, then shows frozen values with no error.
- **Subscribing once at startup**: after a reconnect with a clean session the subscription is gone.
- **Crashing on bad JSON**: a single malformed retained message kills the process on startup, every time.
- **Unbounded series**: the chart slows down over hours as the data array grows.
- **QoS 0 for alarms**: alarm/critical topics should use QoS 1 (at-least-once); QoS 0 may silently drop the one message that mattered.

## Example

`example/mqtt-demo.js` — run in mock mode (no broker, no dependencies):

```bash
node example/mqtt-demo.js --mock --count 5
```

Or against the public test broker (publishes and subscribes on the same topic,
so the demo is self-contained):

```bash
npm install        # installs the mqtt package
node example/mqtt-demo.js --broker mqtt://test.mosquitto.org:1883 --count 5
```

## Verification

- `node --check example/mqtt-demo.js` passes.
- Mock mode was run and printed 5 parsed readings with no errors.
- Live-broker mode was attempted from this Linux VM but the VM's egress proxy
  blocks raw MQTT TCP (and WebSocket) to public brokers, so it could not be
  verified here — see `example/README.md`. Try it on a normal network.
