# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0]

### Added

- Initial release: `ExperimentalInfoFetcher` and `fetch_experimental_info` for
  fetching normalised experimental metadata from the PDBe `experiment` endpoint.
- Normalisation to a compact record branching on experimental method:
  - `x_ray_diffraction` → resolution (`resolution_high`), spacegroup, cell
  - `electron_microscopy` → resolution
  - otherwise → `nmr`, resolution `None`
- Self-contained embedded PDBe HTTP client (`http.py`) with retry on 429/5xx and
  best-effort disk caching — **no dependency on the histofyi `providers` library**.
- CLI: `histo-experimental-info-fetch PDB_ID ... [--output DIR] [--cache-dir DIR] [--refresh] [--json]`.
- Library `ExperimentalInfoFetcher.run(pdb_ids, output_dir)` returns per-entry
  results with normalised info and errors; optional per-entry JSON output.
- Tests over real committed PDBe fixtures (X-ray 1ao7, EM 6zp5, NMR 2k9j),
  network-free via a stubbed HTTP layer.
