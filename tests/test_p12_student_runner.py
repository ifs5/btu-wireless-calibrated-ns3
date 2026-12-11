"""P12 specialized student orchestration input and CSV checks, no ns-3 needed."""
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("p12_matrix",ROOT/"scripts/run_p12_matrix.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class P12MatrixTests(unittest.TestCase):
    def setUp(self):
        self.matrix=json.loads((ROOT/"projects/P12/matrix.json").read_text())
        self.cal={"n_textbook":2.0,"n_median":0.489060}
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def test_four_scenarios_smoke(self):
        jobs=mod.build_cases(self.matrix,self.cal,True)
        self.assertEqual(len(jobs),4)
        self.assertEqual([j[0] for j in jobs],
                         ["same-P0","same-P1","separate-P0","separate-P1"])
        self.assertTrue(all(j[3]==1 for j in jobs))

    def test_full_matrix_20_jobs(self):
        jobs=mod.build_cases(self.matrix,self.cal,False)
        self.assertEqual(len(jobs),20)
        self.assertEqual({j[3] for j in jobs},{1,2,3,4,5})

    def test_tampered_channel_flag_rejected(self):
        m=json.loads(json.dumps(self.matrix))
        m["cases"][2]["args"]["channelPlan"]="same"
        with self.assertRaisesRegex(mod.P12RunError,"etiketi"):
            mod.build_cases(m,self.cal,False)

    def test_wrong_band_rejected(self):
        m=json.loads(json.dumps(self.matrix))
        m["base_args"]["bandGHz"]=2.4
        with self.assertRaises(mod.P12RunError):
            mod.build_cases(m,self.cal,True)

    def fixture(self):
        jobs=mod.build_cases(self.matrix,self.cal,True)
        rows=[]
        for sid,label,plan,run,args in jobs:
            rows.append({"project_id":"P12","scenario_id":sid,
                         "model_label":label,"channel_plan":plan,"run":str(run),
                         "band_ghz":"5","path_loss_exponent":str(args["pathLossExponent"]),
                         "reference_loss_db":"46.427183","n_sta":"10",
                         "aggregate_throughput_mbps":"5.5","pdr_pct":"90.0",
                         "mean_delay_ms":"1.5","jain_fairness":"0.95"})
        file=self.root/"p12.csv"
        with file.open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
        return file,jobs,rows

    def write_rows(self,file,rows):
        with file.open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)

    def test_valid_smoke_csv(self):
        file,jobs,_=self.fixture()
        mod.validate(file,jobs)

    def test_wrong_plan_in_csv_rejected(self):
        file,jobs,rows=self.fixture()
        rows[2]["channel_plan"]="same"
        self.write_rows(file,rows)
        with self.assertRaisesRegex(mod.P12RunError,"channel_plan"):
            mod.validate(file,jobs)

    def test_missing_run_rejected(self):
        file,jobs,rows=self.fixture()
        self.write_rows(file,rows[:-1])
        with self.assertRaises(mod.P12RunError):
            mod.validate(file,jobs)


if __name__=="__main__":
    unittest.main()
