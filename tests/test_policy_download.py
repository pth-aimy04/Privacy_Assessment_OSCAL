from pathlib import Path
import pytest


def test_bad_cached_archive_refused_without_overwrite(tmp_path):
    from dt102.policy_data import download_policy_archives
    p=tmp_path/'MAPP_Corpus.zip';p.write_bytes(b'broken cache')
    with pytest.raises(ValueError,match='checksum'):
        download_policy_archives(tmp_path)
    assert p.read_bytes()==b'broken cache'


def test_verified_real_cache_is_reused():
    from dt102.policy_data import download_policy_archives
    p=Path('data/raw/external/2026-12-14')
    if not (p/'OPP-115_v1_0.zip').exists():pytest.skip('Real archives not present')
    result=download_policy_archives(p)
    assert all(item['cache_used'] for item in result['sources'])
    assert all(item['zip_crc_valid'] for item in result['sources'])
