# God's Eye View: 3D Geospatial Intelligence

**Earthquake Cluster Explorer — Historical USGS Analysis and Synthetic 3D Visualization**

A reproducible geospatial visualization project combining historical earthquake clustering, grid-based spatial analysis, an interactive Three.js globe, and a synthetic public demonstration. "God's Eye View" is the portfolio project name; the only implemented application is the Earthquake Cluster Explorer described below. It is retrospective, not real-time, and performs no monitoring, surveillance or intelligence gathering.

The explorer is a local, descriptive and historical view of **one frozen USGS earthquake snapshot** (events with M4.5+ from 2024-01-01 to 2024-02-01, one query). A reproducible Python analysis assigns DBSCAN groups and grid cells. A 3D globe and an accessible table share one selection and show every source field, including missing ones.

[Open the public synthetic demo](https://ryanjbush.github.io/Gods-Eye-View-3D-Geospatial-Intelligence/). The public demo uses invented fixture points, not real earthquakes.

**This is not a forecast, a hazard estimate, or a validated seismological model.** DBSCAN groups are algorithmic groupings of map proximity, not ground truth. A month mixes mainshocks, aftershocks and unrelated seismicity, and catalogue completeness varies by region.

Contract and decisions: [docs/contract.md](docs/contract.md). Reviewed fixtures: [docs/fixture-table.md](docs/fixture-table.md). Work log: [docs/implementation-log.md](docs/implementation-log.md).

## Real data stays local

The real snapshot and everything derived from it live only in git-ignored local paths: `data/raw/`, `data/derived/`, `reports/local/`. Redistribution terms for this multi-contributor extract are unresolved, so it is not in any tracked file, CI artifact, log or distributable build. Confirm applicable catalogue and contributor terms before any public release. Source credit: U.S. Geological Survey, Earthquake Hazards Program / ANSS ComCat.

How that is kept true (two separate paths, enforced in code):

- **Distributable path.** `npm run build` and the demo use the synthetic fixture only. The build plugin ([web/plugins/data-separation.ts](web/plugins/data-separation.ts)) emits exactly two data files from `web/demo-data/`, and refuses them unless their raw-source hash equals the SHA-256 of the checked-in fixture, so a real artifact is rejected even if mislabelled. Nothing is copied implicitly (`publicDir` is off).
- **Local real-data path.** `npm run local` starts the Vite *dev server* in `--mode local-data`, which serves `data/derived/` at `/local-data/*` straight from disk. That mode can never run a build, and no other mode serves those URLs. Nothing real is copied into `web/`, and the `real` pipeline command writes only under `data/` and `reports/local/`.
- **Checks.** `scripts/verify_bundle.py web/dist` checks a built bundle against an allowlist of files and byte-compares its data with a fresh regeneration from the fixture. `scripts/check_tracked_files.py` fails if reserved paths or real-looking IDs are tracked. Scans for IDs and `dataset_kind: real` are supplemental; neither they nor the allowlist can prove arbitrary future code or assets contain no real data. Review changes before sharing. Focused tests: `web/tests/separation.test.ts`, `tests/test_bundle.py`.
- A real-data view carries a banner: for this computer only, do not share, publish or bundle it. Do not screenshot or share the local viewer.

## Setup (Python 3.13, Node 22.12+)

```bash
py -3.13 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.lock
```

Set `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH='src'`) for the commands below.

## Tests

```bash
.venv/Scripts/python -m pytest -q
cd web && npm ci && npm test
```

`requirements.lock` is the full tested set; `requirements.in` lists the direct pins (scikit-learn 1.7.2, pytest 8.4.2).

## Run on synthetic fixtures (no real data)

```bash
python -m quakeexplorer build --input fixtures/synthetic_usgs.geojson --out-dir web/demo-data --dataset-kind synthetic
cd web && npm run build && npm run preview
python ../scripts/verify_bundle.py dist
```

Then open http://127.0.0.1:4173. The page shows a "Synthetic fixture data" banner. `web/demo-data/` is generated and git-ignored.

## Run on the local real snapshot

On the prepared Windows installation, double-click **Launch Explorer.pyw** (or the desktop shortcut). It starts the local viewer without opening a terminal. The shortcut depends on this project folder, Python and Node remaining installed on this computer.

The original ComCat response contained 623 records and 442,192 bytes. Its approximate acquisition time was November 15, 2026, 06:03–06:04 UTC. The [historical pin](docs/historical-pin.json) records the original FDSN query, source SHA-256, acquisition notes and three expected artifact hashes.

If you have the original GeoJSON, install it into the local data directory and reproduce the outputs:

```bash
python scripts/historical_snapshot.py --source /path/to/usgs-2024-01_m4.5.geojson
python -m quakeexplorer real
python scripts/historical_snapshot.py --verify-output
cd web && npm run local
```

To try the public source, use `python scripts/historical_snapshot.py --fetch` in place of `--source`. Both acquisition modes require the original byte count and hash before installing the snapshot and its local sidecars. A repeat request at 20:38 UTC on November 30, 2026 returned the same 623 event IDs in order but a different SHA-256 (`4b4613d51ce79a0023f391ecc6ec0f1847ca60b5f8b0badde4bda7c455c3d299`). The response generation time changed, and one record's update time, felt count and significance changed. The current query alone could therefore not reproduce the original analysis byte for byte.

The preferred network is US for 616 events, AK for five and PR for two. The separate source lists also include USAUTO, PT and AT. [Alaska Earthquake Center citation guidance](https://earthquake.alaska.edu/data_citation_guidelines) and the [Puerto Rico Seismic Network catalog](https://redsismica.uprm.edu/english/seismicity/catalogues/general_catalogue.php) describe attribution and access. USGS distinguishes its own government works from third-party contributions, and the ANSS policy describes access and source attribution. I could not establish permission to mirror this exact multi-network file from those terms. The public repository distributes the query and checksums; exact historical reproduction requires a matching local copy. [USGS data licensing](https://www.usgs.gov/data-management/data-licensing) · [ANSS data and products policy](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/atoms/files/ANSS_Data_Products_Policy1.pdf)

Then open http://127.0.0.1:5174/?data=local. `real` validates in strict mode (any rejected record fails with no partial output), checks the recorded SHA-256, builds twice and compares bytes, and writes `data/derived/` and `reports/local/evaluation.md`. It never re-fetches and copies nothing into `web/`. The viewer additionally refuses to join `events.json` to an analysis unless the SHA-256 of the loaded `events.json` bytes equals the `events_sha256` recorded in `analysis.json`. `?data=local` against a built bundle (`npm run preview`) finds nothing, by design.

## Layout

| Path | Purpose |
|---|---|
| `src/quakeexplorer/` | validation, grid, DBSCAN, metrics, artifacts, evaluation, CLI |
| `tests/` | pytest suite built from the reviewed fixture table (the independent oracle) |
| `fixtures/synthetic_usgs.geojson` | invented, USGS-shaped input; regenerate with `scripts/make_fixtures.py` |
| `web/` | Vite + TypeScript + Three.js viewer, no backend, no map tiles, no API key |

## Viewer notes

- One selection controller is shared by the globe, table and inspector. Table rows are real buttons: Tab to the list, then arrow keys, Home and End move and select; the table works with no WebGL.
- Marker shape and color both encode the group, and the table and legend carry text labels. Size encodes magnitude only.
- Text is inserted with `textContent`. A link is offered only for an https URL on exactly `earthquake.usgs.gov` with no credentials or port.
- Production builds carry a Content-Security-Policy that allows only same-origin requests.
- On `pagehide` the globe and table are disposed. If the browser restores the page from the back-forward cache (`pageshow` with `persisted`), they are rebuilt and the selection is restored. A page that is really going away also drops the selection.
- `?webgl=off` forces the no-WebGL fallback for testing. It simulates the failure; it is not a real WebGL-less browser.
- Coastlines are bundled offline from Natural Earth 1:110m coastline v4.1.0, source repository commit `ca96624a56bd078437bca8184e78163e5039ad19`, file SHA-256 `851f581ff5ffb844deed8ae1a9ce22e3c4bb3d74fa342cadb5d8e39b41ae7c3c`. Natural Earth describes its data as [public domain](https://www.naturalearthdata.com/about/terms-of-use/); this separate data asset is not covered by the project's MIT code license.

## Limits and what is not claimed

Hosted CI passed for commit `c775b23` ([workflow run](https://github.com/RyanJBush/Gods-Eye-View-3D-Geospatial-Intelligence/actions/runs/43692802108)). The table fallback was also checked in headless Chrome with WebGL disabled. No OS-level offline test, genuine back-forward-cache restore, screen-reader or usability study, or performance or memory measurement exists yet. See the implementation log for what was actually run.

## License

Original project code is available under the [MIT License](LICENSE). This license does not cover the USGS snapshot or third-party dependencies; see their respective terms.
