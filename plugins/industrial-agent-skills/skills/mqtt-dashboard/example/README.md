# mqtt-dashboard example

## Run

```bash
# Mock mode — no broker, no dependencies
node mqtt-demo.js --mock --count 5

# Live mode — needs the mqtt package first
npm install
node mqtt-demo.js --broker mqtt://test.mosquitto.org:1883 --count 5
```

## Verification (recorded 2026-12-09)

- `node --check mqtt-demo.js` — pass.
- Mock mode — pass, 5/5 readings valid, exit 0.
- Live mode — **not verifiable from this Linux VM**: the VM's egress proxy
  blocks raw TCP to public MQTT brokers. The TCP connect succeeds but the
  proxy answers with `muse: Other TCP connections is turned off for this
  assistant`, which the MQTT client rejects as a malformed packet. The
  WebSocket transport (`ws://test.mosquitto.org:8080/mqtt`) fails the same way
  (non-HTTP response to the handshake). The demo code is standard `mqtt`
  package usage and should run on a normal network — please try it there.
