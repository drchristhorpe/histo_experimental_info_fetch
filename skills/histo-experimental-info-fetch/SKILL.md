---
name: histo-experimental-info-fetch
description: >
  Fetch normalised experimental metadata for PDB entries from the PDBe REST API —
  experimental method (X-ray / electron microscopy / NMR), resolution, and for
  X-ray structures the spacegroup and unit cell. Use when you need the resolution
  or experimental method of one or more deposited structures, e.g. to judge
  structure quality when choosing which structure to benchmark against. Ships a
  Python library, the histo-experimental-info-fetch CLI, and this skill.
---

# histo-experimental-info-fetch

Fetch and normalise experimental info for PDB entries from PDBe. Part of the
histo_tools family; self-contained (embeds its own PDBe HTTP client, no
dependency on the histofyi `providers` library).

## When to use

You have one or more PDB codes and need their experimental method and resolution
(and cell/spacegroup for X-ray) — typically to compare deposited structures of
the same complex and pick the best one.

## CLI

```bash
histo-experimental-info-fetch 1ao7 6zp5 2k9j          # table
histo-experimental-info-fetch 1ao7 --json             # full result JSON
histo-experimental-info-fetch 1ao7 -o ./experimental  # write {pdb_id}.json per entry
```

Options: `--output/-o DIR`, `--cache-dir DIR`, `--refresh`, `--json`.

## Library

```python
from histo_experimental_info_fetch import fetch_experimental_info, ExperimentalInfoFetcher

fetch_experimental_info("1ao7")
# {"experimental_method": "x_ray_diffraction", "resolution": 2.6,
#  "spacegroup": "C 1 2 1", "cell": {...}}

ExperimentalInfoFetcher().run(["1ao7", "6zp5"], output_dir="./experimental/")
```

## Output shape

Normalised per entry:

- **X-ray** → `experimental_method="x_ray_diffraction"`, `resolution` (the
  high-resolution limit), `spacegroup`, `cell`.
- **EM** → `experimental_method="electron_microscopy"`, `resolution`.
- **NMR / other** → `experimental_method="nmr"`, `resolution=None`.

## Notes

- Resolution for X-ray is `resolution_high` (the number crystallographers quote),
  not the low-resolution limit.
- `resolution` is `None` for NMR — treat "no resolution" as expected, not an error.
- Data source: `https://www.ebi.ac.uk/pdbe/api/pdb/entry/experiment/{pdb_id}`.
- Complements `histo_pdbe_fetch` (coordinates) and `histo_structure_completeness`
  (observed-residue completeness) for structure selection.
