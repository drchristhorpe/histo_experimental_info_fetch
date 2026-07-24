"""PDBe experiment-endpoint access + normalisation.

Wraps the PDBe REST ``experiment`` endpoint:
  https://www.ebi.ac.uk/pdbe/api/pdb/entry/experiment/{pdb_id}

and normalises its (verbose, method-dependent) payload into a compact,
consistent experimental-info record. This is a self-contained reimplementation
of the fetch logic in the histofyi pipeline's ``fetch_experimental_data`` action,
with no dependency on the ``providers`` library.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from histo_experimental_info_fetch.http import DEFAULT_CACHE_DIR, cached_get

PDBE_EXPERIMENT_API = "https://www.ebi.ac.uk/pdbe/api/pdb/entry/experiment"

# Normalised experimental-method slugs.
X_RAY = "x_ray_diffraction"
ELECTRON_MICROSCOPY = "electron_microscopy"
NMR = "nmr"


def _slugify(text: str) -> str:
    """Lowercase, non-alphanumeric-to-underscore slug (matches histofyi slugify)."""
    return re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")


def fetch_experiment_record(pdb_id: str, cache_dir: Path | None = None,
                            refresh: bool = False) -> dict | None:
    """Return the raw first experiment record for ``pdb_id`` (lowercased), or None."""
    cache_dir = cache_dir if cache_dir is not None else DEFAULT_CACHE_DIR
    pid = pdb_id.lower()
    text = cached_get(f"{PDBE_EXPERIMENT_API}/{pid}", cache_dir, refresh)
    if not text:
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    rows = data.get(pid)
    if not rows:
        return None
    return rows[0] if isinstance(rows, list) else rows


def normalise_experiment(record: dict) -> dict:
    """Normalise a raw PDBe experiment record into a compact experimental-info dict.

    Output keys: experimental_method (slug), resolution (float|None), and — for
    X-ray — spacegroup and cell. Mirrors the histofyi pipeline's branching:
      x_ray_diffraction -> resolution = resolution_high, plus spacegroup + cell
      electron_microscopy -> resolution = resolution
      anything else       -> nmr, resolution = None
    """
    method_slug = _slugify(record.get("experimental_method", ""))
    info: dict = {}
    if method_slug == X_RAY:
        info["experimental_method"] = X_RAY
        info["resolution"] = record.get("resolution_high")
        info["spacegroup"] = record.get("spacegroup")
        info["cell"] = record.get("cell")
    elif method_slug == ELECTRON_MICROSCOPY:
        info["experimental_method"] = ELECTRON_MICROSCOPY
        info["resolution"] = record.get("resolution")
    else:
        info["experimental_method"] = NMR
        info["resolution"] = None
    return info


def fetch_experimental_info(pdb_id: str, cache_dir: Path | None = None,
                            refresh: bool = False) -> dict | None:
    """Fetch and normalise experimental info for one PDB id, or None if absent."""
    record = fetch_experiment_record(pdb_id, cache_dir, refresh)
    if record is None:
        return None
    return normalise_experiment(record)
