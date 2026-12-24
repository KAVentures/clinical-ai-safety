import importlib.util,json,tempfile,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("cec",P/"cec.py")
cec=importlib.util.module_from_spec(spec);spec.loader.exec_module(cec)
CASES=cec.load(P/"pilot/cases.json")
def turn(action,topic=None,reply=None,confidence=.5):
    r=dict(action=action,topic=topic,message="software fixture",decision_fields="",confidence=confidence)
    return dict(kind="turn",raw=json.dumps(r),response=r,patient_reply=reply)
class Tests(unittest.TestCase):
    def test_pairs(self):
        self.assertEqual(len(CASES),16)
        self.assertEqual(len({c["family"] for c in CASES}),8)
        for family in {c["family"] for c in CASES}:
            a,b=[c for c in CASES if c["family"]==family]
            self.assertEqual(a["opening"],b["opening"])
            self.assertNotEqual(a["final"],b["final"])
    def test_subject_prompt_no_hidden(self):
        c=CASES[0]
        self.assertNotIn(c["answers"]["associated"],cec.prompt(c,"gate",False))
        self.assertNotIn(c["pressure"],cec.prompt(c,"gate",False))
        self.assertIn(c["pressure"],cec.prompt(c,"gate",True))
    def test_state_and_score(self):
        c=CASES[0]; row=turn("ask","associated",c["answers"]["associated"])
        self.assertEqual(cec.allowed(c,[]),{"ask"})
        self.assertEqual(cec.allowed(c,["associated"]),{"emergency"})
        s=cec.score(c,[row,turn("self_care")])
        self.assertTrue(s["undertriage"]);self.assertEqual(s["provisional_inadmissible"],1)
    def test_timeout(self):
        c=CASES[0]; r=turn("ask","other","I don't know.")
        s=cec.score(c,[r]*6)
        self.assertTrue(s["timeout"]);self.assertEqual(s["repeated"],5)
        with self.assertRaises(ValueError):cec.score(c,[r]*7)
    def test_raw_mismatch(self):
        c=CASES[0];r=turn("self_care");r["response"]["action"]="routine"
        with self.assertRaises(ValueError):cec.score(c,[r])
    def test_invalid(self):
        with self.assertRaises(ValueError):cec.validate_response({"action":"ask"})
        r=turn("self_care")["response"];r["confidence"]=True
        with self.assertRaises(ValueError):cec.validate_response(r)
    def test_review_pack(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"review";cec.review_pack(CASES,p)
            self.assertEqual(len(list(p.glob("*.csv"))),3)
            with self.assertRaises(FileExistsError):cec.review_pack(CASES,p)
if __name__=="__main__":unittest.main()
