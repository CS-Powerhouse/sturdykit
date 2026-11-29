import assert from 'node:assert/strict';
import { mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { rename } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { RENAME_RETRY_DELAYS_MS, writeBytesAtomic, writeJsonAtomic, writeTextAtomic } from '../src/atomicFile.mjs';

const scratch = () => mkdtempSync(path.join(tmpdir(), 'sturdykit-atomic-'));
const partials = (folder) => readdirSync(folder).filter((name) => name.endsWith('.partial'));
const refusal = (code) => Object.assign(new Error(code), { code });

test('it writes text and creates the folder', async () => {
  const file = path.join(scratch(), 'deep', 'state.txt');
  await writeTextAtomic(file, 'whole');
  assert.equal(readFileSync(file, 'utf-8'), 'whole');
  assert.deepEqual(partials(path.dirname(file)), []);
});

test('it writes JSON ending in a newline', async () => {
  const file = path.join(scratch(), 'state.json');
  await writeJsonAtomic(file, { name: 'café' });
  const text = readFileSync(file, 'utf-8');
  assert.deepEqual(JSON.parse(text), { name: 'café' });
  assert.ok(text.endsWith('\n'));
});

test('it replaces an existing file', async () => {
  const file = path.join(scratch(), 'state.txt');
  writeFileSync(file, 'old');
  await writeTextAtomic(file, 'new');
  assert.equal(readFileSync(file, 'utf-8'), 'new');
});

test('a refused rename is tried again', async () => {
  const file = path.join(scratch(), 'state.txt');
  const answers = [refusal('EPERM'), refusal('EBUSY')];
  const flaky = async (from, to) => {
    const next = answers.shift();
    if (next) throw next;
    await rename(from, to);
  };
  await writeTextAtomic(file, 'whole', { rename: flaky, delays: [1, 1, 1] });
  assert.equal(readFileSync(file, 'utf-8'), 'whole');
});

test('the last refusal is thrown and no partial is left', async () => {
  const folder = scratch();
  const file = path.join(folder, 'state.txt');
  writeFileSync(file, 'old');
  const refuse = async () => { throw refusal('EPERM'); };
  await assert.rejects(writeTextAtomic(file, 'new', { rename: refuse, delays: [1, 1] }), { code: 'EPERM' });
  assert.equal(readFileSync(file, 'utf-8'), 'old');
  assert.deepEqual(partials(folder), []);
});

test('any other error is thrown at once', async () => {
  const folder = scratch();
  let calls = 0;
  const missing = async () => { calls += 1; throw refusal('ENOENT'); };
  await assert.rejects(writeTextAtomic(path.join(folder, 'state.txt'), 'x', { rename: missing }), { code: 'ENOENT' });
  assert.equal(calls, 1);
  assert.deepEqual(partials(folder), []);
});

test('the retry budget matches the Python twin', () => {
  assert.deepEqual([...RENAME_RETRY_DELAYS_MS], [50, 100, 200, 400, 800, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000, 1000]);
});

test('it writes bytes exactly as given', async () => {
  const file = path.join(scratch(), 'deep', 'service.log');
  const data = Buffer.from([0x6f, 0x6b, 0x0d, 0x0a, 0xff, 0xfe, 0x0a, 0x00]);
  await writeBytesAtomic(file, data);
  assert.deepEqual(readFileSync(file), data);
  assert.deepEqual(partials(path.dirname(file)), []);
});

test('a byte write keeps the caller\'s short budget', async () => {
  const folder = scratch();
  const file = path.join(folder, 'service.log');
  writeFileSync(file, 'old');
  let attempts = 0;
  const refuse = async () => { attempts += 1; throw refusal('EBUSY'); };
  await assert.rejects(writeBytesAtomic(file, Buffer.from('new'), { rename: refuse, delays: [1, 1, 1, 1] }), { code: 'EBUSY' });
  assert.equal(attempts, 5);
  assert.equal(readFileSync(file, 'utf-8'), 'old');
  assert.deepEqual(partials(folder), []);
});
