import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('..', import.meta.url));
function run(input) {
  const inDir = mkdtempSync(join(tmpdir(), 'in-'));
  const outDir = mkdtempSync(join(tmpdir(), 'out-'));
  writeFileSync(join(inDir, 'case.in'), input);
  const r = spawnSync('python3', [join(root, 'main.py')], { env: { ...process.env, I: inDir, O: outDir }, encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  return readFileSync(join(outDir, 'case.out'), 'utf8');
}
test('brief example, with the corrected third answer', () => {
  assert.equal(run('3\n12\n28\n999999937\n'), '28\n56\n999999938\n');
  assert.equal(run('1\n1000000016000000063\n'), '1000000018000000080\n');
});
test('edges: 2, prime powers, pseudoprimes, Carmichael, 2^61, repeats', () => {
  assert.equal(
    run('8\n2\n4\n2047\n561\n3215031751\n2305843009213693952\n720720\n720720\n'),
    '3\n7\n2160\n864\n3240747008\n4611686018427387903\n3249792\n3249792\n',
  );
});
