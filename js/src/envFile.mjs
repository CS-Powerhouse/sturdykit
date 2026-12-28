/**
 * Reads a `KEY=VALUE` login file; the JS twin of sturdykit.env_file, with the
 * same rules: a leading byte order mark skipped, lines ended at LF, CRLF or CR
 * only, blank and `#` lines skipped, an optional `export ` dropped, a single-
 * or double-quoted value taken up to its closing quote (double quotes unescape
 * `\"`, `\\` and `\n`), and an unquoted value stripped with anything from ` #`
 * onward treated as a comment. Nothing here logs a value.
 */
import { readFileSync } from 'node:fs';

const EXPORT_PREFIX = 'export ';
const DOUBLE_QUOTE_ESCAPES = { '"': '"', '\\': '\\', n: '\n' };

/** Every key the file sets. Throws the filesystem error when it cannot be read. */
export function readEnvFile(file) {
  const values = {};
  for (const line of readFileSync(file, 'utf-8').split(/\r\n?|\n/)) {
    const entry = parseLine(line);
    if (entry) values[entry[0]] = entry[1];
  }
  return values;
}

function parseLine(line) {
  let stripped = line.trim();
  if (!stripped || stripped.startsWith('#') || !stripped.includes('=')) return null;
  if (stripped.startsWith(EXPORT_PREFIX)) stripped = stripped.slice(EXPORT_PREFIX.length);
  const split = stripped.indexOf('=');
  const key = stripped.slice(0, split).trim();
  if (!key) return null;
  return [key, parseValue(stripped.slice(split + 1).trim())];
}

function parseValue(raw) {
  if (raw.startsWith("'")) {
    const closing = raw.indexOf("'", 1);
    return closing === -1 ? raw.slice(1) : raw.slice(1, closing);
  }
  if (raw.startsWith('"')) return unescapeDoubleQuoted(raw.slice(1));
  const comment = raw.indexOf(' #');
  return (comment === -1 ? raw : raw.slice(0, comment)).trim();
}

function unescapeDoubleQuoted(body) {
  let out = '';
  for (let index = 0; index < body.length; index += 1) {
    const char = body[index];
    if (char === '"') break;
    const next = body[index + 1];
    if (char === '\\' && next !== undefined && next in DOUBLE_QUOTE_ESCAPES) {
      out += DOUBLE_QUOTE_ESCAPES[next];
      index += 1;
      continue;
    }
    out += char;
  }
  return out;
}
