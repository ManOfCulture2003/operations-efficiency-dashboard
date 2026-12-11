import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import pytest
from operations_efficiency_dashboard import build_report


def test_manifest_matches_filtered_exports_without_private_paths(tmp_path):
    source = tmp_path / 'private-source.csv'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n'
                      '2026-01-01,A,100,10,20\n2026-01-01,B,200,0,0\n')
    paths = build_report(input_path=source, output_dir=tmp_path/'out', machine='A')
    text = paths['report_manifest.json'].read_text()
    manifest = json.loads(text)
    assert manifest['selected_rows'] == 1
    assert manifest['filters'] == {'start': None, 'end': None, 'machine': 'A'}
    assert manifest['synthetic_seed'] is None
    assert source.name not in text and str(tmp_path) not in text
    assert manifest['sha256'] == {name: hashlib.sha256(path.read_bytes()).hexdigest()
                                  for name, path in paths.items() if name != 'report_manifest.json'}


def test_failed_refresh_keeps_previous_manifest(tmp_path):
    paths = build_report(input_path=None, output_dir=tmp_path, seed=1, days=2)
    original = paths['report_manifest.json'].read_bytes()
    with patch('operations_efficiency_dashboard.save_chart', side_effect=OSError('chart failed')):
        with pytest.raises(OSError):
            build_report(input_path=None, output_dir=tmp_path, seed=2, days=2)
    assert paths['report_manifest.json'].read_bytes() == original
    old = json.loads(original)
    assert old['synthetic_seed'] == 1
    assert hashlib.sha256(paths['records.csv'].read_bytes()).hexdigest() != old['sha256']['records.csv']


def test_manifest_cannot_overwrite_source(tmp_path):
    source = tmp_path / 'report_manifest.json'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n2026-01-01,A,100,10,20\n')
    original = source.read_bytes()
    with pytest.raises(ValueError, match='overwrite'):
        build_report(input_path=source, output_dir=tmp_path)
    assert source.read_bytes() == original


def test_partial_manifest_write_preserves_previous_copy(tmp_path):
    target = tmp_path / 'report_manifest.json'
    target.write_text('previous complete manifest')
    write_text = Path.write_text
    def interrupted(path, text, *args, **kwargs):
        if path.suffix == '.json':
            path.write_bytes(b'partial')
            raise OSError('manifest write failed')
        return write_text(path, text, *args, **kwargs)
    with patch.object(Path, 'write_text', interrupted), pytest.raises(OSError, match='manifest'):
        build_report(input_path=None, output_dir=tmp_path, days=2)
    assert target.read_text() == 'previous complete manifest'
    assert not list(tmp_path.glob('.report-*'))
