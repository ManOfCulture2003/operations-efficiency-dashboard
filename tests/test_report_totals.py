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
    assert '<dd id="total-operations">1,000</dd>' in html
    assert '<dd id="total-delayed">10</dd>' in html
    assert '<dd id="total-minutes">20</dd>' in html
    assert '<dd id="overall-delay-rate">1.00%</dd>' in html
    paths = build_report(input_path=source, output_dir=output, start='2026-01-02', machine='A')
    html = paths['report.html'].read_text(encoding='utf-8')
    assert '<dd id="total-operations">100</dd>' in html
    assert '<dd id="overall-delay-rate">10.00%</dd>' in html
