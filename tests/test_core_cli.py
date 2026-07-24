"""Core + CLI tests, with the HTTP layer stubbed to read committed fixtures."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from histo_experimental_info_fetch import ExperimentalInfoFetcher
from histo_experimental_info_fetch.cli import main
import histo_experimental_info_fetch.sources.pdbe as pdbe

FIX = Path(__file__).parent / "fixtures" / "pdbe"


@pytest.fixture(autouse=True)
def stub_http(monkeypatch):
    """Replace cached_get with a fixture reader — no network in tests."""
    def fake_get(url, cache_dir, refresh=False, **kw):
        pid = url.rstrip("/").split("/")[-1].lower()
        f = FIX / f"{pid}-experiment.json"
        return f.read_text() if f.exists() else None
    monkeypatch.setattr(pdbe, "cached_get", fake_get)


def test_fetch_one_xray():
    res = ExperimentalInfoFetcher().fetch_one("1AO7")
    assert res["found"] and res["pdb_id"] == "1ao7"
    assert res["experimental_info"]["resolution"] == 2.6


def test_fetch_one_missing():
    res = ExperimentalInfoFetcher().fetch_one("9zzz")
    assert not res["found"]
    assert res["experimental_info"] is None


def test_run_writes_json(tmp_path):
    out = tmp_path / "exp"
    r = ExperimentalInfoFetcher().run(["1ao7", "6zp5", "2k9j"], out)
    assert r["total_found"] == 3 and r["total_pdbs"] == 3
    written = json.loads((out / "1ao7.json").read_text())
    assert written["experimental_method"] == "x_ray_diffraction"


def test_cli_table():
    res = CliRunner().invoke(main, ["1ao7", "6zp5"])
    assert res.exit_code == 0
    assert "x_ray_diffraction" in res.output and "electron_microscopy" in res.output


def test_cli_json():
    res = CliRunner().invoke(main, ["1ao7", "--json"])
    assert res.exit_code == 0
    assert "total_found" in res.output
