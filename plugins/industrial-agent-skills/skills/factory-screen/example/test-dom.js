#!/usr/bin/env node
'use strict';
// Headless DOM-stub test for the factory-screen demo (example/index.html).
// No browser, no dependencies. Run: node test-dom.js
// Exits 0 when all assertions pass, 1 otherwise.
//
// The stub implements only what the demo's inline script uses:
// getElementById / createElement / body.classList, addEventListener,
// click, classList, textContent / innerHTML, style, setAttribute,
// setInterval / setTimeout (captured, run manually).

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');

let failures = 0;
let total = 0;
function check(name, cond, detail) {
  total++;
  if (cond) console.log('  ok - ' + name);
  else { failures++; console.log('  FAIL - ' + name + (detail ? ' (' + detail + ')' : '')); }
}

// ---------- static checks on the HTML source ----------
console.log('static checks:');
const ids = [...html.matchAll(/id="([^"]+)"/g)].map((m) => m[1]);
const dupes = [...new Set(ids.filter((id, i) => ids.indexOf(id) !== i))];
check('all element ids unique (' + ids.length + ' ids)', dupes.length === 0, 'dupes: ' + dupes.join(','));
check('no http(s):// URLs', !/https?:\/\//.test(html));
check('no <img> tags', !/<img[\s>]/.test(html));
check('no <link> tags', !/<link[\s>]/.test(html));
check('no external script src', !/<script[^>]+src=/.test(html));
check('viewport meta present',
  /<meta name="viewport" content="width=device-width, initial-scale=1">/.test(html));
check('touch targets use 44px minimum height', /min-height: 44px/.test(html));
check('alarm banner is sticky', /\.alarm-banner \{[^}]*position: sticky/.test(html));

// ---------- minimal DOM stub ----------
const registry = {};
class El {
  constructor(tag) {
    this.tagName = (tag || 'div').toUpperCase();
    this.children = [];
    this.style = {};
    this.dataset = {};
    this._attrs = {};
    this._cls = new Set();
    this._handlers = {};
    this._text = '';
    this._html = '';
    this.disabled = false;
  }
  get classList() {
    const self = this;
    return {
      add: (...c) => c.forEach((x) => self._cls.add(x)),
      remove: (...c) => c.forEach((x) => self._cls.delete(x)),
      toggle: (c, force) => {
        if (force === undefined) force = !self._cls.has(c);
        if (force) self._cls.add(c); else self._cls.delete(c);
        return force;
      },
      contains: (c) => self._cls.has(c),
    };
  }
  get className() { return [...this._cls].join(' '); }
  set className(v) { this._cls = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get textContent() { return this._text; }
  set textContent(v) { this._text = String(v); }
  get innerHTML() { return this._html; }
  set innerHTML(v) {
    this._html = String(v);
    this._text = String(v).replace(/<[^>]*>/g, '');
    this.children = [];
  }
  setAttribute(k, v) {
    this._attrs[k] = String(v);
    if (k === 'id') registry[this._attrs[k]] = this;
  }
  getAttribute(k) { return this._attrs[k] === undefined ? null : this._attrs[k]; }
  addEventListener(ev, fn) { (this._handlers[ev] = this._handlers[ev] || []).push(fn); }
  click() { (this._handlers.click || []).forEach((f) => f()); }
  appendChild(child) { this.children.push(child); return child; }
}

const documentStub = {
  getElementById: (id) => registry[id] || (registry[id] = new El('div')),
  createElement: (tag) => new El(tag),
  querySelectorAll: () => [],
  body: new El('body'),
};

const intervals = [];
const timeouts = [];
const sandbox = {
  console,
  document: documentStub,
  setInterval: (fn) => { intervals.push(fn); return intervals.length; },
  setTimeout: (fn) => { timeouts.push(fn); return timeouts.length; },
  clearInterval: () => {},
  clearTimeout: () => {},
};
sandbox.window = sandbox;

const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.error('no inline script found in index.html'); process.exit(1); }

// Seed the text the real HTML markup carries (the stub does not parse HTML).
documentStub.getElementById('valveState').textContent = 'OPEN';
documentStub.getElementById('convState').textContent = 'RUNNING';
documentStub.getElementById('valveBtn').textContent = 'Close valve';
documentStub.getElementById('convBtn').textContent = 'Stop conveyor';
documentStub.getElementById('modeBtn').textContent = '高性能模式';
documentStub.getElementById('linkBtn').textContent = '模拟断线';

vm.runInNewContext(m[1], sandbox, { filename: 'index.html inline script' });

const $ = (id) => documentStub.getElementById(id);
const runTimeouts = () => { while (timeouts.length) timeouts.shift()(); };
const runTick = () => { intervals.forEach((fn) => fn()); };

// ---------- behavioural assertions ----------
console.log('behaviour checks:');

// initial state
check('initial valve OPEN', $('valveState').textContent === 'OPEN', $('valveState').textContent);
check('initial conveyor RUNNING', $('convState').textContent === 'RUNNING', $('convState').textContent);
check('initial alarm count 2', $('kpiAlarms').textContent === '2', $('kpiAlarms').textContent);
check('alarm banner shows highest-priority first-up alarm',
  $('alarmBanner').textContent.includes('P2') &&
  $('alarmBanner').textContent.includes('首报') &&
  $('alarmBanner').textContent.includes('CV-301') &&
  $('alarmBanner').textContent.includes('未确认 2'),
  $('alarmBanner').textContent);
check('alarms sorted by priority (P2 row first)',
  $('alarmList').children[0].getAttribute('id') === 'alarm-a2',
  $('alarmList').children[0].getAttribute('id'));
check('priority badge is text, not colour alone',
  $('alarm-a2').children[0].innerHTML.includes('P2 高') &&
  $('alarm-a2').children[0].innerHTML.includes('首报'),
  $('alarm-a2').children[0].innerHTML);
check('alarm row carries consequence and response time',
  $('alarm-a2').children[1].textContent.includes('后果：输送线跳停') &&
  $('alarm-a2').children[1].textContent.includes('响应：10 分钟内'),
  $('alarm-a2').children[1].textContent);
$('pt-valve').click();
check('faceplate alarm carries priority and response time',
  $('fpAlarms').innerHTML.includes('P3 中') && $('fpAlarms').innerHTML.includes('响应 30 分钟内'),
  $('fpAlarms').innerHTML);
$('fpClose').click();
$('shelve-a2').click();
check('shelving drops active alarm count to 1', $('kpiAlarms').textContent === '1',
  $('kpiAlarms').textContent);
check('shelved alarm row is visibly marked', $('alarm-a2').classList.contains('shelved'));
check('banner falls through to next priority while shelved',
  $('alarmBanner').textContent.includes('P3') && $('alarmBanner').textContent.includes('已搁置 1'),
  $('alarmBanner').textContent);
$('shelve-a2').click();
check('unshelving restores active alarm count and P2 banner',
  $('kpiAlarms').textContent === '2' && $('alarmBanner').textContent.includes('P2'),
  $('kpiAlarms').textContent + ' / ' + $('alarmBanner').textContent);
check('initial F-101 bar at 46.7%', $('bar-f101-temp').style.left === '46.7%',
  $('bar-f101-temp').style.left);
check('trend polyline has 30 points',
  ($('trend-f101').getAttribute('points') || '').split(' ').length === 30,
  $('trend-f101').getAttribute('points'));
check('clock ticks to real time format',
  runTick() === undefined && /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} · mock$/.test($('clockEl').textContent),
  $('clockEl').textContent);
$('shelve-a2').click();
check('shelved row shows remaining shelve time',
  /已搁置 · 剩余 \d{2}:\d{2}/.test($('alarm-a2').children[1].textContent),
  $('alarm-a2').children[1].textContent);
check('shelving sets a 30-minute expiry',
  sandbox.__demo.alarms[1].shelvedUntil > Date.now() + 29 * 60 * 1000 &&
  sandbox.__demo.shelveMs === 30 * 60 * 1000,
  String(sandbox.__demo.alarms[1].shelvedUntil));
sandbox.__demo.alarms[1].shelvedUntil = Date.now() - 1; // simulate the 30 minutes passing
runTick();
check('shelve expiry auto-restores the alarm',
  $('kpiAlarms').textContent === '2' && !$('alarm-a2').classList.contains('shelved') &&
  $('alarmBanner').textContent.includes('P2'),
  $('kpiAlarms').textContent + ' / ' + $('alarmBanner').textContent);

// valve: intermediate state, then settled state (old 14 assertions, adapted)
$('valveBtn').click();
check('valve click 1 -> CLOSING (intermediate)', $('valveState').textContent === 'CLOSING',
  $('valveState').textContent);
runTimeouts();
check('valve settles CLOSED', $('valveState').textContent === 'CLOSED', $('valveState').textContent);
check('pipe has .closed', $('pipe').classList.contains('closed'));
check('valve has .closed', $('valve').classList.contains('closed'));
check('valve button becomes Open valve', $('valveBtn').textContent === 'Open valve',
  $('valveBtn').textContent);
$('valveBtn').click();
check('valve click 2 -> OPENING (intermediate)', $('valveState').textContent === 'OPENING',
  $('valveState').textContent);
runTimeouts();
check('valve settles OPEN', $('valveState').textContent === 'OPEN', $('valveState').textContent);
check('pipe .closed cleared', !$('pipe').classList.contains('closed'));
check('valve .closed cleared', !$('valve').classList.contains('closed'));
check('valve button becomes Close valve', $('valveBtn').textContent === 'Close valve',
  $('valveBtn').textContent);

// conveyor (old assertions)
$('convBtn').click();
check('conveyor click 1 -> STOPPED', $('convState').textContent === 'STOPPED', $('convState').textContent);
check('conveyor has .stopped', $('conveyor').classList.contains('stopped'));
check('conveyor button becomes Start conveyor', $('convBtn').textContent === 'Start conveyor',
  $('convBtn').textContent);
$('convBtn').click();
check('conveyor click 2 -> RUNNING', $('convState').textContent === 'RUNNING', $('convState').textContent);
check('conveyor .stopped cleared', !$('conveyor').classList.contains('stopped'));
check('conveyor button becomes Stop conveyor', $('convBtn').textContent === 'Stop conveyor',
  $('convBtn').textContent);

// high-performance mode
$('modeBtn').click();
check('mode toggle adds .hpm to body', documentStub.body.classList.contains('hpm'));
check('mode button becomes 墙屏模式', $('modeBtn').textContent === '墙屏模式', $('modeBtn').textContent);
$('modeBtn').click();
check('mode toggle removes .hpm', !documentStub.body.classList.contains('hpm'));
check('mode button back to 高性能模式', $('modeBtn').textContent === '高性能模式',
  $('modeBtn').textContent);

// faceplate (detail card)
$('tank1').click();
check('faceplate opens on tank click', $('fp').style.display === 'block', $('fp').style.display);
check('faceplate title is F-101', ($('fpTitle').textContent || '').includes('F-101'),
  $('fpTitle').textContent);
$('fpClose').click();
check('faceplate closes on close button', $('fp').style.display === 'none', $('fp').style.display);
$('pt-lk').click();
check('faceplate opens from panel title (LK-401)', ($('fpTitle').textContent || '').includes('LK-401'),
  $('fpTitle').textContent);
$('fpBackdrop').click();
check('faceplate closes on backdrop click', $('fp').style.display === 'none', $('fp').style.display);

// alarm acknowledge
$('ack-a1').click();
check('alarm count drops to 1 after ack', $('kpiAlarms').textContent === '1', $('kpiAlarms').textContent);
check('acked alarm row has .acked', $('alarm-a1').classList.contains('acked'));
check('ack button becomes 已确认', $('ack-a1').textContent === '已确认', $('ack-a1').textContent);

// link drop / stale
$('linkBtn').click();
check('link drop adds .link-down to body', documentStub.body.classList.contains('link-down'));
check('stale badge shows', $('staleBadge').style.display === 'inline-block',
  $('staleBadge').style.display);
const frozen = $('v-f101-temp').textContent;
runTick();
check('values frozen while link down', $('v-f101-temp').textContent === frozen,
  $('v-f101-temp').textContent + ' vs ' + frozen);
$('linkBtn').click();
check('link restore removes .link-down', !documentStub.body.classList.contains('link-down'));
check('stale badge hides on restore', $('staleBadge').style.display === 'none',
  $('staleBadge').style.display);

// out-of-band colouring (force values, then update)
sandbox.S.f101Temp = 45;
sandbox.updateAll();
check('45.0 °C (outside normal band) is warn',
  $('v-f101-temp').className.includes('warn'), $('v-f101-temp').className);
check('bar mark is warn', $('bar-f101-temp').className.includes('warn'),
  $('bar-f101-temp').className);
sandbox.S.f101Temp = 52;
sandbox.updateAll();
check('52 °C (beyond limits) is bad',
  $('v-f101-temp').className.includes('bad'), $('v-f101-temp').className);
sandbox.S.f101Temp = 42.0;
sandbox.updateAll();
check('back in band clears warn/bad',
  !$('v-f101-temp').className.includes('warn') && !$('v-f101-temp').className.includes('bad'),
  $('v-f101-temp').className);

console.log('\n' + (total - failures) + '/' + total + ' assertions passed');
process.exit(failures ? 1 : 0);
