from unittest.mock import patch
import sys
import pandas as pd
import pytest
import operations_efficiency_dashboard as app


def test_machine_filter_applies_to_every_export_with_date_filter(tmp_path):
    source = tmp_path / 'source.csv'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n'
                      '2026-01-01,NA,999,999,999\n'
                      '2026-01-02,NA,100,10,20\n'
                      '2026-01-03,NA,300,0,0\n'
                      '2026-01-02,B,900,900,900\n')
    original = source.read_bytes()
    output = tmp_path / 'out'
    with patch.object(sys, 'argv', ['report', '--input', str(source), '--output-dir', str(output), '--machine', 'NA', '--start', '2026-01-02']):
        assert app.main() == 0
    records = pd.read_csv(output / 'records.csv', keep_default_na=False)
    machines = pd.read_csv(output / 'machine_kpis.csv', keep_default_na=False)
    daily = pd.read_csv(output / 'daily_kpis.csv')
    assert records.Machine.tolist() == ['NA', 'NA']
    assert machines.Machine.tolist() == ['NA']
    for table in (records, machines, daily):
        assert table.Operations.sum() == 400
        assert table.DelayedOperations.sum() == 10
    assert machines.RecordedDays.tolist() == [2]
    html = (output / 'report.html').read_text(encoding='utf-8')
    assert '<td>NA</td>' in html and '<td>B</td>' not in html
    assert source.read_bytes() == original


@pytest.mark.parametrize('machine', ['missing', '', '=formula', True])
def test_invalid_or_unmatched_machine_preserves_previous_report(tmp_path, machine):
    output = tmp_path / 'out'
    output.mkdir()
    previous = output / 'report.html'
    previous.write_text('previous report')
    with pytest.raises(ValueError, match='[Mm]achine'):
        app.build_report(input_path=None, output_dir=output, days=2, machine=machine)
    assert previous.read_text() == 'previous report'
    assert list(output.iterdir()) == [previous]
