import hashlib
import json
import pytest


def test_nested_catalog_and_checksum(tmp_path):
    from dt102.catalog import load_controls
    p = tmp_path / "catalog.json"
    p.write_text(json.dumps({"catalog": {"groups": [{"groups": [{"controls": [
        {"id": "ac-3", "title": "Access", "controls": [{"id": "ac-3.1", "title": "Extra"}]}]}]}]}}))
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    assert set(load_controls(p, digest)) == {"AC-3", "AC-3.1"}
    with pytest.raises(ValueError, match="checksum"):
        load_controls(p, "0" * 64)
    with pytest.raises(FileNotFoundError):
        load_controls(tmp_path / "missing", digest)


def test_missing_control_id_is_rejected(tmp_path):
    from dt102.catalog import load_controls
    p = tmp_path / "catalog.json"
    p.write_text('{"catalog":{"controls":[{"title":"No ID"}]}}')
    with pytest.raises(ValueError, match="control ID"):
        load_controls(p, hashlib.sha256(p.read_bytes()).hexdigest())


@pytest.mark.parametrize("content", [{"catalog": {}}, {"catalog": {"groups": "invalid"}}, {"other": {}}])
def test_malformed_or_empty_catalog_rejected(tmp_path, content):
    from dt102.catalog import load_controls
    p = tmp_path / "bad.json"
    p.write_text(json.dumps(content))
    with pytest.raises(ValueError, match="catalog"):
        load_controls(p, hashlib.sha256(p.read_bytes()).hexdigest())
