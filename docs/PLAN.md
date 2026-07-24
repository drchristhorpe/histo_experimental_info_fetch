# histo_experimental_info_fetch design plan

## 1. Purpose

Fetch and normalise experimental metadata for PDB entries from the PDBe REST
API: the experimental method, the resolution, and — for X-ray structures — the
spacegroup and unit cell. This is the data needed to judge structure quality
when choosing which deposited structure to benchmark against.

The normalisation logic is a standalone reimplementation of the histofyi
pipeline's `fetch_experimental_data` action; the original depended on the
`providers` library and a pipeline harness, both removed here.

## 2. Data source: PDBe experiment endpoint

```
https://www.ebi.ac.uk/pdbe/api/pdb/entry/experiment/{pdb_id}
```

PDB ids are lowercased in the URL. The response is
`{pdb_id: [ {experimental_method, resolution, resolution_high, spacegroup, cell, ...} ]}`;
the first record is used.

## 3. Normalisation (the key design decision)

The raw record is method-dependent and verbose. It is reduced to a compact,
consistent dict, branching on a slug of `experimental_method`:

- `x_ray_diffraction` → resolution = **`resolution_high`** (the high-resolution
  limit, the number crystallographers quote), plus `spacegroup` and `cell`.
- `electron_microscopy` → resolution = `resolution` (EM has no `resolution_high`).
- anything else → treated as `nmr`, resolution = `None` (NMR ensembles have no
  single resolution).

This reproduces the original pipeline's three-way branch exactly. Keeping the
slug set explicit (rather than passing the raw method string through) means
downstream code can compare on a small fixed vocabulary.

## 4. Self-containment

The original action imported `PDBeProvider` from the `providers` package, which
wraps a shared `httpProvider`. Here a minimal `http.py` (cached GET with retry
on 429/5xx and graceful 404 → None) is embedded, and `sources/pdbe.py` builds
the endpoint URL and does the normalisation. No external histofyi dependency.

## 5. Caching

HTTP responses are cached on disk (default `~/.cache/histo_experimental_info_fetch`,
override with `--cache-dir`) keyed by URL hash. Caching is **best-effort**: if
the cache directory can't be created or written (locked-down environments), the
client silently fetches without caching rather than failing.

## 6. Scope

Fetch + normalise experimental info only. It does not fetch coordinates,
compute completeness, or select structures — those are separate histo_tools
(`histo_pdbe_fetch`, `histo_structure_completeness`). Keeping this tool to one
job keeps it composable.

## 7. Testing

Tests run against real committed PDBe fixtures for all three method classes
(X-ray `1ao7`, EM `6zp5`, NMR `2k9j`). The pure `normalise_experiment` function
is tested directly; core/CLI paths are tested with the HTTP layer monkeypatched
to read fixtures, so the suite needs no network.
