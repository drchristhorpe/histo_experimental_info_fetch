"""Normalisation tests over real committed PDBe fixtures (offline)."""

import json
from pathlib import Path

from histo_experimental_info_fetch.sources.pdbe import (
    ELECTRON_MICROSCOPY,
    NMR,
    X_RAY,
    normalise_experiment,
    _slugify,
)

FIX = Path(__file__).parent / "fixtures" / "pdbe"


def _record(pdb_id):
    d = json.loads((FIX / f"{pdb_id}-experiment.json").read_text())
    return d[pdb_id.lower()][0]


def test_xray_normalisation():
    info = normalise_experiment(_record("1ao7"))
    assert info["experimental_method"] == X_RAY
    assert info["resolution"] == 2.6            # resolution_high, not resolution_low
    assert info["spacegroup"] == "C 1 2 1"
    assert info["cell"]["a"] == 229.3


def test_em_normalisation():
    info = normalise_experiment(_record("6zp5"))
    assert info["experimental_method"] == ELECTRON_MICROSCOPY
    assert info["resolution"] == 3.1
    assert "spacegroup" not in info             # EM has no spacegroup/cell


def test_nmr_normalisation():
    info = normalise_experiment(_record("2k9j"))
    assert info["experimental_method"] == NMR
    assert info["resolution"] is None


def test_slugify():
    assert _slugify("X-ray diffraction") == "x_ray_diffraction"
    assert _slugify("Electron Microscopy") == "electron_microscopy"
    assert _slugify("Solution NMR") == "solution_nmr"


def test_unknown_method_falls_back_to_nmr():
    info = normalise_experiment({"experimental_method": "Neutron Diffraction",
                                 "resolution": 1.5})
    assert info["experimental_method"] == NMR
    assert info["resolution"] is None
