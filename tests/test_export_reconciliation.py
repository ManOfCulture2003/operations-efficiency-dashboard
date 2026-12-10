from html.parser import HTMLParser
import pandas as pd
from operations_efficiency_dashboard import build_report


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], [], None
        self.in_machine_table = False
    def handle_starttag(self, tag, attrs):
        if tag == 'table': self.in_machine_table = dict(attrs).get('id') == 'machine-kpis'
        if not self.in_machine_table: return
        if tag == 'tr': self.row = []
        if tag == 'td': self.cell = ''
    def handle_data(self, data):
        if self.cell is not None: self.cell += data
    def handle_endtag(self, tag):
        if tag == 'table': self.in_machine_table = False
        if not self.in_machine_table: return
        if tag == 'td':
            self.row.append(self.cell)
            self.cell = None
        if tag == 'tr' and self.row: self.rows.append(self.row)


def test_filtered_exports_and_html_reconcile_to_source(tmp_path):
    source = tmp_path / 'source.csv'
    source.write_text('Date,Machine,Operations,DelayedOperations,DelayMinutes\n'
                      '2026-01-01,NA,9999,9999,9999\n'
                      '2026-01-02,NA,100,10,30\n'
                      '2026-01-03,NA,900,0,0\n'
                      '2026-01-02,B,100,0,0\n'
                      '2026-01-03,B,300,30,60\n'
                      '2026-01-04,B,8888,8888,8888\n')
    original = source.read_bytes()
    paths = build_report(input_path=source, output_dir=tmp_path / 'out',
                         start='2026-01-02', end='2026-01-03')
    records = pd.read_csv(paths['records.csv'], keep_default_na=False)
    machines = pd.read_csv(paths['machine_kpis.csv'], keep_default_na=False).set_index('Machine')
    daily = pd.read_csv(paths['daily_kpis.csv']).set_index('Date')
    assert len(records) == 4
    for table in [records, machines, daily]:
        assert table['Operations'].sum() == 1400
        assert table['DelayedOperations'].sum() == 40
        assert table['DelayMinutes'].sum() == 90
    assert machines.loc['NA', 'DelayIncidencePct'] == 1
    assert machines.loc['B', 'DelayIncidencePct'] == 7.5
    assert daily['DelayIncidencePct'].to_dict() == {'2026-01-02': 5, '2026-01-03': 2.5}
    html = TableRows()
    html.feed(paths['report.html'].read_text(encoding='utf-8'))
    assert len(html.rows) == 2
    for row in html.rows:
        machine = machines.loc[row[0]]
        assert [float(value) for value in row[1:6]] == machine[
            ['Operations', 'DelayedOperations', 'DelayMinutes', 'DelayIncidencePct', 'DelayMinutesPerOperation']
        ].tolist()
    assert source.read_bytes() == original
