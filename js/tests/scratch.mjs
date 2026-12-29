import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { after } from 'node:test';

/** Makes a fresh folder for each call; all of a test file's folders are removed when the file ends. */
export function scratchFolders(name) {
  const root = mkdtempSync(path.join(tmpdir(), `sturdykit-${name}-`));
  after(() => rmSync(root, { recursive: true, force: true, maxRetries: 3 }));
  return () => mkdtempSync(path.join(root, 'case-'));
}
