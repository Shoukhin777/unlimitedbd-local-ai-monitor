# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_pressure(self):
        self.assertEqual(run(E)["latest"]["pressure_bp"],8000)
    def test_warning(self):
        self.assertEqual(run(E)["latest"]["state"],"warning")
    def test_changes(self):
        self.assertEqual(run(E)["events"][-1]["unloaded"],["demo-a"])
    def test_critical(self):
        self.assertEqual(run(dict(E,vram_budget_bytes=800))["latest"]["state"],"critical")
    def test_persist(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"x.sqlite");run(dict(E,samples=E["samples"][:1]),db);self.assertEqual(run(dict(E,samples=E["samples"][1:]),db)["events"][0]["loaded"],["demo-b"])
    def test_stale(self):
        self.assertRaises(ValueError,run,dict(E,samples=E["samples"][::-1]))
    def test_retain(self):
        d=copy.deepcopy(E);d["retain"]=2;d["samples"].append(dict(at=30,models=[]));self.assertEqual([x["at"] for x in run(d)["history"]],[20,30])
    def test_duplicate(self):
        d=copy.deepcopy(E);d["samples"][0]["models"]*=2;self.assertRaises(ValueError,run,d)
