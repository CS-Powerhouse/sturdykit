import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { readEnvFile } from '../src/envFile.mjs';

test('env files parse with the same rules as the Python twin', () => {
  const file = path.join(mkdtempSync(path.join(tmpdir(), 'sturdykit-env-')), 'x.env');
  writeFileSync(file, [
    '# comment', 'export A=plain', "B='single # not a comment'", 'C="double \\"escaped\\" \\\\ end" trailing',
    'D=value # a comment', 'E=value#not-a-comment', '  F  =  spaced  ', 'no equals sign', '',
  ].join('\n'), 'utf-8');
  assert.deepEqual(readEnvFile(file), {
    A: 'plain', B: 'single # not a comment', C: 'double "escaped" \\ end', D: 'value', E: 'value#not-a-comment', F: 'spaced',
  });
});

// The Python twin's test reads the same cases, so both readers are fed the same bytes.
const SHARED_CASES = JSON.parse(readFileSync(new URL('../../fixtures/env_file_cases.json', import.meta.url), 'utf-8'));

for (const { name, content, expected } of SHARED_CASES) {
  test(`same as Python: ${name}`, () => {
    const file = path.join(mkdtempSync(path.join(tmpdir(), 'sturdykit-env-')), 'x.env');
    writeFileSync(file, Buffer.from(content, 'utf-8'));
    assert.deepEqual(readEnvFile(file), expected);
  });
}

test('a file that cannot be read throws the filesystem error', () => {
  assert.throws(() => readEnvFile(path.join(tmpdir(), 'sturdykit-no-such-dir', 'missing.env')), { code: 'ENOENT' });
});
