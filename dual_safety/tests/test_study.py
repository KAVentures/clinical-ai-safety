import importlib.util,json,tempfile,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("study",P/"study.py")
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
class TestStudy(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)/"work";s.init(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_plan(self):
        cs,ts,rs=s.load(self.root)
        self.assertEqual(len(cs),30);self.assertEqual(len(ts),1260)
        self.assertEqual(s.status(self.root)["finals_planned"],720)
        for g in s.PROVIDERS:
            es=[t for t in ts if t["generator"]==g and t["arm"]=="E" and t["stage"]=="review"]
            self.assertEqual(sorted([sum(t["provider"]==p for t in es) for p in s.PROVIDERS if p!=g]),[15,15])
    def test_parallel_not_anchored(self):
        cs,ts,rs=s.load(self.root);t=next(t for t in ts if t["arm"]=="F" and t["stage"]=="review")
        self.assertTrue(s.ready(t,rs));prompt=s.task_prompt(t,cs,rs)
        self.assertNotIn("ANONYMOUS DRAFT",prompt);self.assertNotIn("provisional_action",prompt)
    def test_import_and_blind(self):
        cs,ts,rs=s.load(self.root); t=next(t for t in ts if t["arm"]=="B" and t["stage"]=="draft")
        raw=Path(self.temp.name)/"raw.txt";raw.write_text("SOFTWARE FIXTURE ONLY")
        m=s.metadata_template(t["provider"]);m["exposure_notes"]="software fixture, not model run";mp=Path(self.temp.name)/"meta.json";s.write(mp,m)
        s.ingest(self.root,t["id"],raw,mp)
        with self.assertRaises(ValueError):s.ingest(self.root,t["id"],raw,mp)
        cs,ts,rs=s.load(self.root);r=next(x for x in ts if x["arm"]=="E" and x["stage"]=="review" and x["deps"]==[t["id"]])
        self.assertTrue(s.ready(r,rs));self.assertIn("SOFTWARE FIXTURE",s.task_prompt(r,cs,rs))
        mp.unlink();m=s.metadata_template(r["provider"]);m["exposure_notes"]="fixture";s.write(mp,m)
        s.ingest(self.root,r["id"],raw,mp)
        _,ts,rs=s.load(self.root);self.assertEqual(rs[r["id"]]["metadata"]["status"],"invalid")
        final=next(x for x in ts if r["id"] in x["deps"]);self.assertFalse(s.ready(final,rs))
        out=Path(self.temp.name)/"blind";self.assertEqual(s.blind(self.root,out),1)
        item=s.read(out/"answers.json")[0];self.assertEqual(set(item),{"grade_id","conversation","answer"})
        self.assertFalse((out/"PRIVATE_KEY.json").exists())
    def test_pack(self):
        out=Path(self.temp.name)/"pack";self.assertEqual(s.packet(self.root,"Claude",out,3),3)
        for f in out.glob("*.json"):
            t=s.read(f);self.assertNotIn("arm",t);self.assertEqual(t["provider"],"Claude")
if __name__=="__main__":unittest.main()
