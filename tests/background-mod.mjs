import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
const source = readFileSync(new URL('../mods/modern-background/main.js', import.meta.url), 'utf8')
  .replace(/\r\n/g, '\n').replace(/^import .*;\n/gm, '').replace('export default class', 'globalThis.Background = class');
for (const platform of ['macos', 'linux', 'windows']) {
  for (const scenario of ['success', 'failed', 'fallback', 'no-python']) {
    const calls = [], applied = [], errors = [];
    const root = platform === 'windows' ? 'C:\\Users\\Test User 雪\\.config\\herdr-app' : '/home/Test User 雪/.config/herdr-app';
    const context = vm.createContext({
      View: class {}, home: () => root, appHome: () => root, window: () => ({ platform }),
      console: { log() {} },
      readTextFile: async () => '{"type":"row","children":[]}',
      exec: async (cmd, args) => {
        calls.push([cmd, args]);
        if (scenario === 'no-python' || scenario === 'fallback' && calls.length === 1) throw new Error('not found');
        return scenario === 'failed' ? { code: 1, stderr: 'No supported images' }
          : { code: 0, stdout: '{"image":"backgrounds/nocturne-123.png"}' };
      },
      run: (command, args) => applied.push([command, args]), notify: n => errors.push(n),
    });
    vm.runInContext(source, context);
    await new context.Background().pick({ notify() {} });
    const success = ['success', 'fallback'].includes(scenario);
    assert.equal(applied.length, success ? 1 : 0);
    assert.equal(errors.length, success ? 0 : 1);
    assert.equal(calls[0][0], platform === 'windows' ? 'py' : 'python3');
    assert.ok(calls[0][1].includes(`${root}/mods/modern-background/initialize.py`));
    if (platform === 'windows') assert.equal(calls[0][1][0], '-3');
    if (success) assert.equal(applied[0][1].layout.background.image, 'backgrounds/nocturne-123.png');
  }
}
console.log('PASS: macOS/Linux/Windows launchers, paths, fallback and errors');
