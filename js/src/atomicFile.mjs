/**
 * Writing a file whole, so a reader never sees half of it. The JS twin of
 * sturdykit.atomic_file: the text goes to a partial file of its own beside the
 * target, is flushed to disk, and is renamed into place; a crash leaves the old file.
 *
 * A rename Windows refuses (EPERM, EACCES, EBUSY: another process has the target
 * open) is tried again for about ten and a half seconds. Measured with a
 * reader polling the target, 205 of 300 renames were refused at
 * first, the longest for 6.9 s. A caller on a request path passes shorter `delays`.
 *
 * Text, JSON and bytes take the same path; the byte write keeps a file exactly as
 * given, for a caller that rewrites a file it read without decoding it. It writes
 * only the path its caller names.
 */
import { mkdir, open, rename as fsRename, rm } from 'node:fs/promises';
import path from 'node:path';

/** What Windows answers when something else has a file open for a moment. */
export const TRANSIENT_RENAME_ERRORS = Object.freeze(new Set(['EPERM', 'EACCES', 'EBUSY']));

/** Milliseconds waited between tries. Matches sturdykit.atomic_file.RETRY_DELAYS_SECONDS. */
export const RENAME_RETRY_DELAYS_MS = Object.freeze([50, 100, 200, 400, 800, ...Array(9).fill(1000)]);

let writes = 0;

/**
 * Renames FROM onto TO, trying again while Windows refuses for a moment. Throws the last refusal.
 * @param {{ rename?: typeof fsRename, delays?: readonly number[] }} [options] tests pass a rename that fails on cue
 */
export async function renameRetrying(from, to, { rename = fsRename, delays = RENAME_RETRY_DELAYS_MS } = {}) {
  for (let attempt = 0; ; attempt += 1) {
    try {
      await rename(from, to);
      return;
    } catch (error) {
      if (!TRANSIENT_RENAME_ERRORS.has(error.code) || attempt >= delays.length) throw error;
      await new Promise((done) => setTimeout(done, delays[attempt]));
    }
  }
}

/**
 * Replaces FILE with TEXT (UTF-8), creating its folder if needed. The partial name is
 * this write's own, so overlapping writes never share one; a failed write leaves none.
 * @param {{ rename?: typeof fsRename, delays?: readonly number[] }} [options]
 */
export async function writeTextAtomic(file, text, options = {}) {
  await writeWhole(file, text, 'utf-8', options);
}

/**
 * Replaces FILE with DATA (a Buffer or Uint8Array) exactly as given; otherwise as writeTextAtomic.
 * @param {{ rename?: typeof fsRename, delays?: readonly number[] }} [options]
 */
export async function writeBytesAtomic(file, data, options = {}) {
  await writeWhole(file, data, undefined, options);
}

/** Writes CONTENT to a partial of this write's own, syncs it to disk and renames it into place. */
async function writeWhole(file, content, encoding, options) {
  await mkdir(path.dirname(file), { recursive: true });
  writes += 1;
  const partial = `${file}.${process.pid}-${writes}-${Math.random().toString(36).slice(2, 8)}.partial`;
  try {
    const handle = await open(partial, 'w');
    try {
      await handle.writeFile(content, encoding);
      await handle.sync();
    } finally {
      await handle.close();
    }
    await renameRetrying(partial, file, options);
  } catch (error) {
    await rm(partial, { force: true });
    throw error;
  }
}

/**
 * Replaces FILE with DOCUMENT as JSON, ending in a newline.
 * @param {{ indent?: number, rename?: typeof fsRename, delays?: readonly number[] }} [options]
 */
export async function writeJsonAtomic(file, document, { indent = 2, ...options } = {}) {
  await writeTextAtomic(file, `${JSON.stringify(document, null, indent)}\n`, options);
}
