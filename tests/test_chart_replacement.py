from pathlib import Path
from unittest.mock import patch
from matplotlib.figure import Figure
import pytest
import operations_efficiency_dashboard as app


def test_partial_chart_failure_preserves_previous_chart(tmp_path):
    target = tmp_path / 'chart.png'
    target.write_bytes(b'previous chart')
    summary = app.summarize(app.validate_data(app.generate_data(days=1)))
    before = set(app.plt.get_fignums())
    def partial_write(self, path, **kwargs):
        Path(path).write_bytes(b'partial')
        raise OSError('simulated disk failure')
    with patch.object(Figure, 'savefig', partial_write):
        with pytest.raises(OSError, match='simulated'):
            app.save_chart(summary, target, 'DelayIncidencePct', 'Delay rate')
    assert target.read_bytes() == b'previous chart'
    assert list(tmp_path.iterdir()) == [target]
    assert set(app.plt.get_fignums()) == before


def test_success_replaces_chart_and_cleans_temporary_file(tmp_path):
    target = tmp_path / 'chart.png'
    target.write_bytes(b'previous chart')
    summary = app.summarize(app.validate_data(app.generate_data(days=1)))
    app.save_chart(summary, target, 'DelayIncidencePct', 'Delay rate')
    assert target.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    assert list(tmp_path.iterdir()) == [target]


def test_replace_failure_preserves_previous_chart(tmp_path):
    target = tmp_path / 'chart.png'
    target.write_bytes(b'previous chart')
    summary = app.summarize(app.validate_data(app.generate_data(days=1)))
    with patch.object(app.os, 'replace', side_effect=PermissionError('locked')):
        with pytest.raises(PermissionError):
            app.save_chart(summary, target, 'DelayIncidencePct', 'Delay rate')
    assert target.read_bytes() == b'previous chart'
    assert list(tmp_path.iterdir()) == [target]
