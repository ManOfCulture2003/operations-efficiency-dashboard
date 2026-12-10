import pandas as pd
from operations_efficiency_dashboard import build_report


def test_overall_totals_use_selected_counts_not_mean_machine_rates(tmp_path):
    source = tmp_path / 'input.csv'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n'
                      '2026-01-01,A,999,999,999\n'
                      '2026-01-02,A,100,10,20\n'
                      '2026-01-02,B,900,0,0\n')
    output = tmp_path / 'report'
    paths = build_report(input_path=source, output_dir=output, start='2026-01-02')
    html = paths['report.html'].read_text(encoding='utf-8')
    assert "Total operations</th><td>1000</td>" in html
    assert "Delayed operations</th><td>10</td>" in html
    assert "Delay minutes</th><td>20</td>" in html
    assert "Delay incidence (%)</th><td>1.0</td>" in html
    assert pd.read_csv(paths['overall_kpis.csv']).iloc[0]['DelayIncidencePct'] == 1.0
    paths = build_report(input_path=source, output_dir=output, start='2026-01-02', machine='A')
    html = paths['report.html'].read_text(encoding='utf-8')
    assert "Total operations</th><td>100</td>" in html
    assert "Delay incidence (%)</th><td>10.0</td>" in html
    assert pd.read_csv(paths['overall_kpis.csv']).iloc[0]['DelayIncidencePct'] == 10.0
