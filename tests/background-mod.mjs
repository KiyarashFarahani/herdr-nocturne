// Run with node tests/background-mod.mjs. Herdr APIs are mocked; no live layout changes.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const source = readFileSync(new URL('../mods/modern-background/main.js', import.meta.url), 'utf8')
  .replace(/^import .*;\n/gm, '').replace('export default class', 'globalThis.Background = class');
for (const scenario of ['default', 'configured', 'empty', 'missing', 'conversion-failed']) {
  const calls = [], applied = [], errors = [];
  const configured = scenario !== 'default';
  const directory = configured ? '/chosen images' : '/home/Pictures/backgrounds';
  const file = `${directory}/a\\name\n with spaces.png`;
  const context = vm.createContext({
    View: class {}, home: () => '/home', appHome: () => '/app', console: { log() {} },
    readTextFile: async (path) => path.endsWith('nocturne-background.json')
      ? configured ? JSON.stringify({ directory }) : null
      : '{"type":"row","children":[]}',
    exec: async (cmd, args) => {
      calls.push([cmd, args]);
      if (cmd === 'find') {
        return { code: scenario === 'missing' ? 1 : 0, stdout: scenario === 'empty' ? '' : file + '\0', stderr: 'Missing folder' };
      }
      if (cmd === 'sips') {
        return { code: scenario === 'conversion-failed' ? 1 : 0, stderr: 'Conversion failed' };
      }
      return { code: 0 };
    },
    run: (command, args) => applied.push([command, args]), notify: (n) => errors.push(n),
  });
  vm.runInContext(source, context);
  await new context.Background().pick({ notify() {} });
  const find = calls.find(([cmd]) => cmd === 'find');
  assert.equal(find[1][0], directory, scenario);
  assert.equal(find[1].at(-1), '-print0', scenario);
  const sips = calls.find(([cmd]) => cmd === 'sips');
  if (['empty', 'missing'].includes(scenario)) assert.equal(sips, undefined, scenario);
  else assert.equal(sips[1][3], file, scenario);
  const success = ['default', 'configured'].includes(scenario);
  assert.equal(applied.length, success ? 1 : 0, scenario);
  assert.equal(errors.length, success ? 0 : 1, scenario);
  if (success) {
    assert.equal(applied[0][0], 'layout.set');
    assert.match(applied[0][1].layout.background.image, /^backgrounds\/nocturne-\d+\.jpg$/);
  }
}
console.log('PASS: default/saved folder, unusual filenames, missing/empty folder and conversion errors');
