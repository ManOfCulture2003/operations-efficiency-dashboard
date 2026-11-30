from unittest.mock import patch

import pandas as pd
import pytest
from matplotlib.figure import Figure

from operations_efficiency_dashboard import build_report, plt
from test_export_reconciliation import TableRows


def test_sparse_csv_coverage_and_failed_chart_refresh(tmp_path):
    source = tmp_path / 'input.csv'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n'
                      '2026-01-01,NA,10,1,2\n'
                      '2026-01-03,NA,90,0,0\n'
                      '2026-01-03,B,20,2,4\n'
                      '2026-01-04,B,999,999,999\n')
    original = source.read_bytes()
    out = tmp_path / 'out'
    paths = build_report(input_path=source, output_dir=out, end='2026-01-03')
    machines = pd.read_csv(paths['machine_kpis.csv'], keep_default_na=False).set_index('Machine')
    assert machines['Operations'].to_dict() == {'B': 20, 'NA': 100}
    assert machines['RecordedDays'].to_dict() == {'B': 1, 'NA': 2}
    assert machines['UnrecordedDays'].to_dict() == {'B': 2, 'NA': 1}
    assert machines['CalendarDays'].tolist() == [3, 3]
    rows = TableRows()
    rows.feed(paths['report.html'].read_text(encoding='utf-8'))
    assert {row[0]: [int(v) for v in row[-2:]] for row in rows.rows} == {'B': [1, 2], 'NA': [2, 1]}
    previous = {name: path.read_bytes() for name, path in paths.items() if name.endswith('.png')}
    assert all(data.startswith(b'\x89PNG\r\n\x1a\n') for data in previous.values())

    def fail_after_write(self, path, **kwargs):
        path.write_bytes(b'incomplete PNG')
        raise OSError('simulated chart write failure')

    with patch.object(Figure, 'savefig', fail_after_write), pytest.raises(OSError, match='simulated'):
        build_report(input_path=source, output_dir=out, end='2026-01-03')
    assert {name: paths[name].read_bytes() for name in previous} == previous
    assert not list(out.glob('.chart-*'))
    assert not plt.get_fignums()
    assert source.read_bytes() == original
