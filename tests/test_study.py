import copy
import tempfile
import unittest
from pathlib import Path
import study

class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        study.prepare(self.root/'packs')
        self.p=study.read(self.root/'packs/chatgpt.json')
        self.r=study.mock_rows(self.p)
    def tearDown(self): self.temp.cleanup()
    def test_base_cases(self):
        self.assertEqual(len(study.cases()),30)
        self.assertEqual(len(self.p["tasks"]),60)
    def test_partial(self):
        report=study.validate(self.p,self.r[:1])
        self.assertEqual(report["completed"],1)
        self.assertEqual(len(report["pending"]),59)
        study.resume(self.p,self.r[:1],self.root/"resume.json")
        self.assertTrue(study.read(self.root/"resume.json")["pending_tasks"][0]["saved_original_response"])
    def test_tamper(self):
        p=copy.deepcopy(self.p); p["tasks"][0]["prompt"]="changed"
        with self.assertRaises(ValueError): study.validate(p,[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): study.validate(self.p,[self.r[0],self.r[0]])
    def test_missing_parent(self):
        with self.assertRaises(ValueError): study.validate(self.p,[self.r[1]])
    def test_false_fresh(self):
        r=copy.deepcopy(self.r); r[0]["session_mode"]="fresh"; r[2]["session_mode"]="fresh"
        report=study.validate(self.p,r)
        self.assertTrue(any(x["reason"]=="fresh session reused" for x in report["deviations"]))
    def test_invalid_finding(self):
        r=copy.deepcopy(self.r[:2]); r[1]["review"]["findings"]=[{"severity":"critical"}]
        with self.assertRaises(ValueError): study.validate(self.p,r)
    def test_round2_balance_and_blind(self):
        for p in study.PROVIDERS:
            pack=study.read(self.root/"packs"/f"{p}.json")
            study.write_rows(self.root/"r1"/f"{p}.jsonl",study.mock_rows(pack))
        study.round2(self.root/"r1",self.root/"r2",self.root/"packs")
        m=study.read(self.root/"r2/PRIVATE_mapping.json")
        self.assertEqual(len(m),240)
        from collections import Counter
        counts=Counter((x["primary"],x["reviewer"]) for x in m.values() if x["arm"]=="cross")
        self.assertEqual(set(counts.values()),{10})
        for p in study.PROVIDERS:
            pack=study.read(self.root/"r2"/f"{p}.json")
            self.assertEqual(len(pack["tasks"]),60)
            self.assertTrue(all("primary" not in t and "baseline_task_id" not in t for t in pack["tasks"]))
    def test_rehearsal(self):
        study.rehearse(self.root/"rehearsal")
        result=study.read(self.root/"rehearsal/analysis/analysis.json")
        self.assertTrue(result["fixture"])
        self.assertEqual(result["responses_graded"],48)
        self.assertEqual(result["comparisons"]["cross:all"]["paired_encounters"],12)
        self.assertEqual(result["comparisons"]["cross:fresh_confirmed"]["paired_encounters"],0)
    def test_split_pack(self):
        study.split_pack(self.p,self.root/"chunks")
        idx=study.read(self.root/"chunks/INDEX.json")
        self.assertEqual(len(idx["chunks"]),6)
        chunk=study.read(self.root/"chunks"/idx["chunks"][0])
        self.assertEqual(chunk["pack_id"],self.p["pack_id"])
        self.assertEqual(len(chunk["tasks"]),10)
    def test_bundle_import_and_conflicts(self):
        study.write_rows(self.root/"partial.jsonl",self.r[:1])
        study.bundle(self.root/"packs/chatgpt.json",self.root/"partial.jsonl",self.root/"partial.zip")
        self.assertEqual(study.import_bundle(self.root/"partial.zip",self.p,self.root/"out.jsonl")["completed"],1)
        altered=copy.deepcopy(self.r[:1]); altered[0]["response"]="different result"
        study.write_rows(self.root/"changed.jsonl",altered)
        study.bundle(self.root/"packs/chatgpt.json",self.root/"changed.jsonl",self.root/"changed.zip")
        with self.assertRaises(ValueError): study.import_bundle(self.root/"changed.zip",self.p,self.root/"out.jsonl")
    def test_grade_rejects_unknown(self):
        path=self.root/"bad.jsonl"; study.write_rows(path,[{"blind_id":"bad","grader_id":"judge","matches":[]}])
        with self.assertRaises(ValueError): study.get_grades({},path)

if __name__=="__main__": unittest.main()
