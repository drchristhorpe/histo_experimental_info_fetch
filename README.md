# histo_experimental_info_fetch

Fetch **normalised experimental metadata** — experimental method, resolution, and
(for X-ray) spacegroup and unit cell — for PDB entries, from the PDBe REST API.

Part of the [histo_tools](https://github.com/drchristhorpe/histo_tools) family.
Self-contained: it embeds its own small PDBe HTTP client and has **no dependency
on the histofyi `providers` library**.

Ships as a Python library, a `histo-experimental-info-fetch` CLI, and a Claude skill.
Requires Python 3.11+.

## What it returns

For each PDB id, the PDBe `experiment` record is fetched and normalised to a
compact dict:

- **X-ray diffraction** → `{experimental_method: "x_ray_diffraction", resolution, spacegroup, cell}`
  (resolution is the high-resolution limit, `resolution_high`)
- **Electron microscopy** → `{experimental_method: "electron_microscopy", resolution}`
- **anything else (NMR etc.)** → `{experimental_method: "nmr", resolution: null}`

This mirrors the branching in the histofyi pipeline's `fetch_experimental_data`
action, reimplemented standalone.

## Install

```bash
uv sync            # dev environment
uv tool install .  # install the CLI globally
```

## CLI

```bash
histo-experimental-info-fetch PDB_ID [PDB_ID ...] [--output DIR] [--cache-dir DIR] [--refresh] [--json]
```

```bash
histo-experimental-info-fetch 1ao7 6zp5 2k9j
# PDB ID | Method              | Resolution (Å) | Spacegroup
# 1ao7   | x_ray_diffraction   | 2.6            | C 1 2 1
# 6zp5   | electron_microscopy | 3.1            | —
# 2k9j   | nmr                 | —              | —
```

- `--output DIR` writes `{pdb_id}.json` per entry.
- `--json` prints the full result structure instead of the table.
- `--cache-dir` overrides the HTTP cache (default `~/.cache/histo_experimental_info_fetch`);
  caching is best-effort and silently degrades to no-cache if the dir isn't writable.

## Library

```python
from histo_experimental_info_fetch import ExperimentalInfoFetcher, fetch_experimental_info

fetch_experimental_info("1ao7")
# {"experimental_method": "x_ray_diffraction", "resolution": 2.6,
#  "spacegroup": "C 1 2 1", "cell": {"a": 229.3, ...}}

fetcher = ExperimentalInfoFetcher(cache_dir=None, refresh=False)
result = fetcher.run(["1ao7", "6zp5"], output_dir="./experimental/")
# {"results": [{"pdb_id": "1ao7", "found": True, "experimental_info": {...}, "errors": []}, ...],
#  "total_pdbs": 2, "total_found": 2}
```

## Data source

PDBe REST API `experiment` endpoint:
`https://www.ebi.ac.uk/pdbe/api/pdb/entry/experiment/{pdb_id}` (PDB ids lowercased).

## Development

```bash
uv sync && uv run pytest
```

Tests run against real committed PDBe fixtures (X-ray `1ao7`, EM `6zp5`, NMR
`2k9j`) with the HTTP layer stubbed — no network needed. See `docs/PLAN.md` for
design rationale and `CHANGELOG.md` for release history.
