"""Test preservation of original bytes for GitHub-compatible large downloads."""
import hashlib
from pathlib import Path
import sys
import yaml
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.rebuild_large_assets import rebuild

def test_binary_chunks_roundtrip(tmp_path):
    data = b'%PDF-1.7\n' + bytes(range(100)) + b'%%EOF'
    parts = []
    for offset in range(0, len(data), 8):
        part = f'_large_parts/{offset:04}.part'
        path = tmp_path / part
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data[offset:offset+8])
        parts.append(part)
    target = '/assets/legacy/swch/tnp/tnp.pdf'
    manifest = tmp_path / '_data/large_assets.yml'
    manifest.parent.mkdir()
    manifest.write_text(yaml.safe_dump([{'target': target, 'parts': parts, 'size': len(data),
                                         'sha256': hashlib.sha256(data).hexdigest()}]))
    output = tmp_path / '_site'
    assert rebuild(tmp_path, output) == 1
    assert (output / target.lstrip('/')).read_bytes() == data

    (tmp_path / parts[0]).write_bytes(b'wrong')
    with pytest.raises(ValueError, match='Checksum or size mismatch'):
        rebuild(tmp_path, output)
    assert not (output / target.lstrip('/')).exists()
