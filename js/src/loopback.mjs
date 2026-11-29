/**
 * What counts as this machine, and the address of a local service. The JS twin of
 * sturdykit.loopback: one set of the three loopback hosts, accepting every spelling a
 * Host header, URL or socket gives them (any case, `[::1]`, `::ffff:127.0.0.1`).
 */

/** The three hosts that are this machine, in their plain form. */
export const LOOPBACK_HOSTS = Object.freeze(new Set(['127.0.0.1', '::1', 'localhost']));

/** The host a local service is addressed by: an address, not a name, so no resolver is asked. */
export const LOCAL_HOST = '127.0.0.1';

const IPV4_MAPPED = '::ffff:';

/** Whether HOST names this machine. A port is not accepted; split it off first. */
export function isLoopback(host) {
  if (!host) return false;
  let plain = String(host).trim().toLowerCase();
  if (plain.startsWith('[') && plain.endsWith(']')) plain = plain.slice(1, -1);
  if (plain.startsWith(IPV4_MAPPED)) plain = plain.slice(IPV4_MAPPED.length);
  return LOOPBACK_HOSTS.has(plain);
}

/** `http://127.0.0.1:<port>`: the origin of a service on this machine. */
export function localOrigin(port) {
  return `http://${LOCAL_HOST}:${Number.parseInt(port, 10)}`;
}
