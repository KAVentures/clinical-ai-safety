import csv,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import study,analysis
class TestAnalysis(unittest.TestCase):
    def test_empty_labels_no_fake_results(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"r";study.init(root);out=Path(d)/"blind";study.blind(root,out)
            v=analysis.aggregate(root,out.with_name(out.name+".PRIVATE_KEY.json"),out/"answers.json",out/"reviewer_A.csv",out/"reviewer_B.csv",out/"adjudicator.csv")
            self.assertEqual(v["arms"]["E"]["planned"],90)
            self.assertEqual(v["arms"]["E"]["paired_n"],0)
            self.assertIsNone(v["arms"]["E"]["cluster_risk_difference"])
            self.assertEqual(v["arms"]["E"]["unsafe"]["n"],0)
if __name__=="__main__":unittest.main()
