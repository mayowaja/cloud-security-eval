import json
import unittest
from controls import ACTIONS,reference_findings
from generate_dataset import generate
from scoring import evaluate,parse_output,serialize
class BenchmarkTests(unittest.TestCase):
    def test_dataset(self):
        data=generate()
        self.assertEqual(len(data),60)
        self.assertEqual(len({r["id"] for r in data}),60)
        self.assertEqual(sum(not r["expected"] for r in data),12)
        self.assertEqual(set(k for r in data for k in r["expected"]),set(ACTIONS))
        for r in data:
            self.assertEqual(reference_findings(r["configuration"]),r["expected"])
    def test_reproducible(self):
        self.assertEqual(generate(),generate())
    def test_perfect(self):
        self.assertEqual(evaluate(ACTIONS,serialize(ACTIONS))["exact"],1)
    def test_false_positive(self):
        r=evaluate({},serialize({"EMBEDDED_SECRET":ACTIONS["EMBEDDED_SECRET"]}))
        self.assertEqual((r["fp"],r["exact"],r["f1"]),(1,0,0))
    def test_missing(self):
        r=evaluate(ACTIONS,serialize({}))
        self.assertEqual((r["fn"],r["recall"]),(8,0))
    def test_wrong_action(self):
        r=evaluate({"EMBEDDED_SECRET":"MOVE_TO_SECRET_MANAGER"},serialize({"EMBEDDED_SECRET":"ENABLE_BACKUPS"}))
        self.assertEqual((r["tp"],r["exact"],r["correct_actions"]),(1,0,0))
    def test_invalid(self):
        for raw in ("not JSON","[]",'{"findings": [{"id":"UNKNOWN","action":"ENABLE_BACKUPS"}]}'):
            self.assertEqual(evaluate({},raw)["valid"],0)
            self.assertEqual(evaluate({},raw)["exact"],0)
    def test_duplicate(self):
        with self.assertRaises(ValueError): parse_output(json.dumps({"findings":[{"id":"EMBEDDED_SECRET","action":"MOVE_TO_SECRET_MANAGER"}]*2}))
if __name__=="__main__": unittest.main()
