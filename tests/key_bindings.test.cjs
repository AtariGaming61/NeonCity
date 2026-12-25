const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const source = fs.readFileSync('web/game.js', 'utf8');
const start = source.indexOf('function neonFixedKeys()');
const end = source.indexOf('function drawTag()', start);
assert.ok(start >= 0 && end > start);
const context = vm.createContext({ neonKeyBindings: { forward: 'KeyW', jump: 'Space' } });
vm.runInContext(source.slice(start, end), context);

test('phone binding rejects reserved and movement keys', () => {
  for (const code of ['KeyE', 'KeyW', 'Space', 'Tab', 'Digit1', '']) {
    assert.equal(context.canBindPhoneKey(code), false, code);
  }
});

test('phone binding accepts an available letter', () => {
  assert.equal(context.canBindPhoneKey('KeyI'), true);
});
