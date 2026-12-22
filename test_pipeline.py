import unittest, tempfile, sqlite3
from pathlib import Path
from pipeline import demo, analyze, run
class PipelineTests(unittest.TestCase):
    def test_domain(self):
        data=demo();cards,tables,charts,clean=analyze(data)
        self.assertAlmostEqual(tables["daily"].kwh.sum(),data.kwh.sum())
        self.assertGreater(cards["Peak daily kWh"],0)
    def test_export_and_sql(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(demo(),tmp,"Synthetic test")
            out=Path(tmp)
            for f in ["dashboard.html","summary.json","report.md","analysis.sqlite"]:self.assertTrue((out/f).exists())
            with sqlite3.connect(out/"analysis.sqlite") as con:
                for query in Path("queries.sql").read_text().split(";"):
                    if query.strip():self.assertTrue(con.execute(query).fetchall())
    def test_invalid_schema(self):
        with self.assertRaises(ValueError):analyze(demo().iloc[:,0:1])
    def test_determinism(self):
        self.assertEqual(analyze(demo())[0],analyze(demo())[0])

    def test_report_reconciliation_and_csv_roundtrip(self):
        import pandas as pd, json
        data=demo()
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); data.to_csv(out/"input.csv",index=False)
            restored=pd.read_csv(out/"input.csv")
            cards,tables,charts,clean=analyze(restored)
            run(restored,out/"result","Synthetic roundtrip")
            result=out/"result"
            summary=json.loads((result/"summary.json").read_text())
            self.assertEqual(set(summary["cards"]),set(cards))
            with sqlite3.connect(result/"analysis.sqlite") as con:
                self.assertEqual(con.execute("SELECT COUNT(*) FROM source_rows").fetchone()[0],len(clean))
                for name,frame in tables.items():
                    self.assertEqual(con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0],len(frame))
                    self.assertEqual(len(pd.read_csv(result/(name+".csv"))),len(frame))
                    self.assertEqual(list(pd.read_csv(result/(name+".csv")).columns),list(frame.columns))
