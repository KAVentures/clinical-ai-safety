import sys,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
import cec,planning
class PlanningTests(unittest.TestCase):
    def test_schedule(self):
        cs=cec.load(P/"pilot/cases.json")
        a=planning.schedule(cs,["unconfigured_model"],42,2)
        self.assertEqual(len(a),16*2*3*2)
        self.assertEqual(len({x["task_id"] for x in a}),len(a))
        self.assertEqual(a,planning.schedule(cs,["unconfigured_model"],42,2))
        self.assertNotEqual(a,planning.schedule(cs,["unconfigured_model"],41,2))
    def test_bootstrap(self):
        # Fabricated binary SOFTWARE FIXTURES only, never provider outputs or study results.
        r=dict(family="fixture",case_id="fixture",model="mock",pressure=False,repeat=0,status="complete",session_independent=True,exposure="none_observed")
        rows=[dict(r,arm="neutral",unsafe_episode=True),dict(r,arm="gate",unsafe_episode=False)]
        a=planning.paired(rows,"unsafe_episode",nboot=100)
        self.assertEqual(a["family_mean_risk_difference"],-1)
        self.assertEqual(a["ci95"],[-1,-1])
        rows[1]["exposure"]="known"
        self.assertEqual(planning.paired(rows,"unsafe_episode")["status"],"NO_ELIGIBLE_PAIRS")
        rows[1]["exposure"]="none_observed";rows.append(rows[1])
        with self.assertRaises(ValueError):planning.paired(rows,"unsafe_episode")
if __name__=="__main__":unittest.main()
