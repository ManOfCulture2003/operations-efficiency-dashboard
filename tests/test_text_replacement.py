from pathlib import Path
from unittest.mock import patch
import pandas as pd
import pytest
import operations_efficiency_dashboard as app


@pytest.mark.parametrize('target', ['records.csv', 'machine_kpis.csv', 'daily_kpis.csv', 'overall_kpis.csv', 'report.html'])
def test_partial_text_write_preserves_previous_target(tmp_path, target):
    out = tmp_path / 'out'
    out.mkdir()
    previous = out / target
    previous.write_bytes(b'previous complete report')
    csv_write = pd.DataFrame.to_csv
    text_write = Path.write_text
    calls = 0
    def fail_csv(frame, path, *args, **kwargs):
        nonlocal calls
        calls += 1
        if target.endswith('.csv') and calls == ['records.csv','machine_kpis.csv','daily_kpis.csv','overall_kpis.csv'].index(target)+1:
            Path(path).write_bytes(b'partial')
            raise OSError('interrupted export')
        return csv_write(frame, path, *args, **kwargs)
    def fail_html(path, text, *args, **kwargs):
        if target == 'report.html':
            path.write_bytes(b'partial')
            raise OSError('interrupted export')
        return text_write(path, text, *args, **kwargs)
    with patch.object(pd.DataFrame,'to_csv',fail_csv), patch.object(Path,'write_text',fail_html):
        with pytest.raises(OSError, match='interrupted'):
            app.build_report(input_path=None, output_dir=out, days=2)
    assert previous.read_bytes() == b'previous complete report'
    assert not list(out.glob('.report-*'))
