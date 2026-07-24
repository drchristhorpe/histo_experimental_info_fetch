"""Public library API: fetch normalised experimental info for PDB entries.

For each PDB id, fetch the PDBe experiment record and normalise it to a compact
{experimental_method, resolution, [spacegroup, cell]} dict. Optionally write one
JSON file per entry to an output folder.
"""

from __future__ import annotations

import json
from pathlib import Path

from histo_experimental_info_fetch.http import DEFAULT_CACHE_DIR
from histo_experimental_info_fetch.sources.pdbe import fetch_experimental_info


class ExperimentalInfoFetcher:
    """Fetch and normalise PDBe experimental info for one or more PDB entries.

    ``cache_dir`` defaults to ``~/.cache/histo_experimental_info_fetch``;
    ``refresh=True`` bypasses the on-disk cache and re-fetches.
    """

    def __init__(self, cache_dir: Path | None = None, refresh: bool = False) -> None:
        self.cache_dir = cache_dir if cache_dir is not None else DEFAULT_CACHE_DIR
        self.refresh = refresh

    def fetch_one(self, pdb_id: str) -> dict:
        """Fetch experimental info for one PDB id.

        Returns a result dict: {pdb_id (lowercase), found (bool),
        experimental_info (dict|None), errors (list)}.
        """
        pid = pdb_id.lower()
        try:
            info = fetch_experimental_info(pid, self.cache_dir, self.refresh)
        except Exception as e:  # noqa: BLE001 - report, don't abort a batch
            return {"pdb_id": pid, "found": False, "experimental_info": None,
                    "errors": [str(e)]}
        if info is None:
            return {"pdb_id": pid, "found": False, "experimental_info": None,
                    "errors": ["unable_to_fetch_experimental_data"]}
        return {"pdb_id": pid, "found": True, "experimental_info": info, "errors": []}

    def run(self, pdb_ids: list[str], output_dir: str | Path | None = None) -> dict:
        """Fetch experimental info for each PDB id; optionally write per-entry JSON.

        When ``output_dir`` is given, writes ``{output_dir}/{pdb_id}.json`` for each
        entry that resolved. Returns {results: [...], total_pdbs, total_found}.
        """
        out_path = Path(output_dir) if output_dir is not None else None
        if out_path is not None:
            out_path.mkdir(parents=True, exist_ok=True)

        results = []
        found = 0
        for pdb_id in pdb_ids:
            res = self.fetch_one(pdb_id)
            if res["found"]:
                found += 1
                if out_path is not None:
                    (out_path / f"{res['pdb_id']}.json").write_text(
                        json.dumps(res["experimental_info"], indent=2), encoding="utf-8")
            results.append(res)
        return {"results": results, "total_pdbs": len(pdb_ids), "total_found": found}
