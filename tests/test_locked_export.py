from unittest.mock import patch
import pytest
import operations_efficiency_dashboard as app


@pytest.mark.parametrize('name', ['records.csv', 'machine_kpis.csv', 'daily_kpis.csv', 'overall_kpis.csv', 'report.html', 'report_manifest.json'])
def test_locked_target_survives_and_retry_succeeds(tmp_path, name):
    target = tmp_path / name
    target.write_bytes(b'previous complete output')
    replace = app.os.replace
    def locked(source, destination):
        if destination == target:
            raise PermissionError('target is locked')
        return replace(source, destination)
    with patch.object(app.os, 'replace', side_effect=locked):
        with pytest.raises(PermissionError, match='locked'):
            app.build_report(input_path=None, output_dir=tmp_path, days=2)
    assert target.read_bytes() == b'previous complete output'
    assert not list(tmp_path.glob('.report-*'))
    assert not list(tmp_path.glob('.chart-*'))
    result = app.build_report(input_path=None, output_dir=tmp_path, days=2)
    assert target.read_bytes() != b'previous complete output'
    assert all(path.is_file() for path in result.values())
    assert not list(tmp_path.glob('.report-*'))
