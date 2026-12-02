import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import historical_snapshot as snapshot


@pytest.fixture
def source(monkeypatch):
    data = b"synthetic input\n"
    monkeypatch.setattr(snapshot, "PIN", {
        "filename": "fixture.geojson",
        "bytes": len(data),
        "raw_sha256": hashlib.sha256(data).hexdigest(),
        "acquisition": {"method": "fixture"},
    })
    return data


def test_pin_rejects_different_bytes_before_publishing(source, tmp_path):
    with pytest.raises(ValueError, match="differs from the pin"):
        snapshot.install_snapshot(source.upper(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_install_and_retry_with_existing_provenance(source, tmp_path):
    digest = snapshot.install_snapshot(source, tmp_path)
    assert (tmp_path / "fixture.geojson").read_bytes() == source
    assert json.loads((tmp_path / "provenance.local.json").read_bytes()) == {"method": "fixture"}
    sidecar = tmp_path / "fixture.geojson.sha256"
    existing = digest.upper() + "  fixture.geojson\n"
    sidecar.write_text(existing, encoding="ascii")
    assert snapshot.install_snapshot(source, tmp_path) == digest
    assert sidecar.read_text(encoding="ascii") == existing


@pytest.mark.parametrize("filename", ["fixture.geojson", "fixture.geojson.sha256", "provenance.local.json"])
def test_preserves_conflicting_local_file(source, tmp_path, filename):
    (tmp_path / filename).write_bytes(b"{}")
    with pytest.raises(ValueError, match="differs"):
        snapshot.install_snapshot(source, tmp_path)
    assert list(tmp_path.iterdir()) == [tmp_path / filename]
    assert (tmp_path / filename).read_bytes() == b"{}"
