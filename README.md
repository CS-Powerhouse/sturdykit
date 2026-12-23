# sturdykit

Small, dependency-free building blocks for apps that run on the user's own
machine. Each one replaces a few lines that hand-written copies usually get
slightly wrong. Python and JavaScript halves, one version, the same behavior.

| Module | Python | JavaScript | What it answers |
|---|---|---|---|
| `quiet` | `sturdykit.quiet` (`run`, `popen`, `stop_and_collect`, `NO_WINDOW`, `NEW_PROCESS_GROUP`) | none | A child process with no console window on Windows, UTF-8 text output, and a `timeout` that holds even when a grandchild keeps the output open |
| `atomic_file` | `sturdykit.atomic_file` (`AtomicFile`, `write_text`, `write_json`, `write_bytes`, `RETRY_DELAYS_SECONDS`) | `sturdykit/atomicFile` (`writeTextAtomic`, `writeJsonAtomic`, `writeBytesAtomic`, `renameRetrying`) | A file written whole: a partial of its own, flushed, renamed into place, a refused Windows rename tried again |
| `env_file` | `sturdykit.env_file` (`EnvFileReader`) | `sturdykit/envFile` (`readEnvFile`) | A `KEY=VALUE` file read the way python-dotenv reads it, with no dependency |
| `loopback` | `sturdykit.loopback` (`LOOPBACK_HOSTS`, `LOCAL_HOST`, `is_loopback`, `local_origin`) | `sturdykit/loopback` (`LOOPBACK_HOSTS`, `isLoopback`, `localOrigin`) | Whether a host is this machine, in every spelling |
| `dsn` | `sturdykit.dsn` (`parse_dsn`, `format_dsn`, `merge_dsn`, `DsnFormatError`) | none | libpq keyword/value connection strings, without a driver |
| `git_checkout` | `sturdykit.git_checkout` (`GitCheckout`, `head_commit`) | none | A checkout's branch and commit read off `.git`, without starting git |

## Rules it keeps

- **Standard library only** (Python 3.11+), **no dependencies** (Node 20+).
- **Loud failures.** A file that cannot be read raises the filesystem error;
  nothing returns an empty answer that looks like success. The one exception is
  `git_checkout`, where "not a checkout" is an ordinary answer and reads as None.
- **No secret is printed.** Values read by `env_file` never reach a repr, an
  error message or a log line.
- **The halves agree.** A behavior change in one language lands with the same
  change, and the same test, in the other.

## Verification

```cmd
cd python && python -m venv .venv && .venv\Scripts\pip install -e .[dev] && .venv\Scripts\pytest -q
npm test
```

`python/tests/test_version_parity.py` fails when the two versions differ.

## License

MIT; see LICENSE.
