import assert from 'node:assert/strict';
import { test } from 'node:test';
import { LOOPBACK_HOSTS, isLoopback, localOrigin } from '../src/loopback.mjs';

test('every spelling of this machine is loopback', () => {
  for (const host of ['127.0.0.1', '::1', 'localhost', 'LocalHost', '[::1]', '::ffff:127.0.0.1', ' localhost ']) {
    assert.ok(isLoopback(host), host);
  }
});

test('anything else is not', () => {
  for (const host of ['', null, undefined, 'example.com', '192.168.1.10', '127.0.0.2', 'localhost:8080', '[::2]']) {
    assert.ok(!isLoopback(host), String(host));
  }
});

test('the set holds the plain forms, the same as the Python twin', () => {
  assert.deepEqual([...LOOPBACK_HOSTS].sort(), ['127.0.0.1', '::1', 'localhost']);
});

test('a local origin is an address, not a name', () => {
  assert.equal(localOrigin(8000), 'http://127.0.0.1:8000');
});
