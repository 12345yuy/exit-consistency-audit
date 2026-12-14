# exit-consistency-audit

Layer-by-layer reconciliation of a browser session's declared identity
against its observed network exit, aggregated into one verdict. Shell
only — multi-module pure functions and design notes, no probing
implementation and no real data.

## What it does

Observations are passed in as data; the audit performs no probing itself.
Five layers each return `consistent`, `inconsistent`, or `unknown`
(missing data is unknown, never guessed into consistent):

- **timezone** — declared UTC offset vs exit geography offset, within a
  tolerance (`check_timezone`).
- **locale** — declared language prefix vs the languages expected for the
  exit region (`check_locale`).
- **webrtc** — addresses observed via WebRTC vs the exit address; any
  differing public address is inconsistent (`check_webrtc`).
- **dns** — resolver locality vs exit region; a local resolver behind a
  remote exit is inconsistent (`check_dns`).
- **version** — claimed browser major version vs the major version the
  TLS/header fingerprint actually shows (`check_version`).

`aggregate` folds the layers: any inconsistent layer makes the verdict
`inconsistent`; otherwise any unknown layer makes it `inconclusive`;
all consistent (and at least one layer evaluated) is `consistent`.
`run_audit(observation)` runs all five from one dict.

## Not a leak detector

Single-layer WebRTC/DNS leak testers and anti-leak extensions already
exist and do the measuring. This shell is the step after measurement:
declaration-vs-observed reconciliation across layers, with unknown kept
honest instead of averaged away. It generates no traffic and discovers
nothing by itself.

## Where the idea comes from

Cleaning the browser layer was not the finish line. In layer-by-layer
testing of real sessions, a session could present a clean browser surface
and still fall on the layers around it: timezone and language disagreeing
with the exit geography, WebRTC revealing an address that was not the
exit, DNS resolving locally behind a remote exit, and TLS/header details
contradicting the claimed browser version. Each mismatch only appeared
when that layer was checked against the declaration — hence an audit shape
that checks every layer explicitly and refuses to call missing data
consistent.

## Design notes

- Per-layer three-state results; aggregation precedence is
  inconsistent > inconclusive > consistent, and an empty audit is
  inconclusive, not consistent.
- A region missing from the locale map is `unknown`, not inconsistent —
  the map is configuration, not ground truth.
- Modules: `src/layers.py` (five checks), `src/verdict.py`
  (`aggregate`, `run_audit`), `src/cli.py` (JSON in, JSON out, exit code).
  Pure functions throughout; observations are inputs.
- Example values only (TEST-NET-3 addresses, example regions); never
  commit real observations — `config.example.yaml` shows the shape and
  real observation files are gitignored.

## Usage

```bash
python3 -m src.cli observation.json
```

`observation.json` keys: `declared_offset_min`, `exit_offset_min`,
`tolerance_min` (optional, default 60), `declared_language`,
`exit_region`, `region_languages`, `webrtc_addresses`, `exit_address`,
`dns_resolver_region`, `dns_resolver_is_local`, `claimed_major`,
`observed_major`. See `config.example.yaml` for an example document.
Output JSON: per-layer results plus `verdict`, `counts`,
`inconsistent_layers`, `unknown_layers`.
Exit code 0 consistent, 1 inconsistent, 2 inconclusive.

## Tests

```bash
python3 -m unittest discover -s test
```

## License

MIT — see `LICENSE`.
