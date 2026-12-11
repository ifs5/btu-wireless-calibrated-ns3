"""P12 starter pilot preflight/CSV unit tests; no ns-3 C++ is run here."""
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "p12_starter_pilot", ROOT / "scripts/p12_starter_pilot.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class P12StarterTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT / "projects/P12/matrix.json").read_text())
        self.c = {"calibration_id": "class_calibration_v2",
                  "n_textbook": 2.0, "n_median": 0.489060}
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)

    def sample(self):
        return [
            {"project_id":"P12","scenario_id":f"same-{p}",
             "model_label":f"{p}-textbook" if p=="P0" else "P1-calibrated",
             "band_ghz":"5.000000","n_sta":"10","path_loss_exponent":f"{n:.6f}",
             "reference_loss_db":"46.427183","pdr_pct":"94.0",
             "aggregate_throughput_mbps":"2.0","mean_delay_ms":"1.0",
             "jain_fairness":"0.9","channel_plan":"same"}
            for p, n in (("P0",2),("P1",0.489060))
        ]

    def write(self, rows):
        path=self.root/"pilot.csv"
        with path.open("w",newline="") as file:
            writer=csv.DictWriter(file,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
        return path

    def test_p12_matrix_p0_p1_selection(self):
        s=mod.select_same_pilot(self.m,self.c)
        self.assertEqual([x[0] for x in s],["same-P0","same-P1"])
        self.assertEqual([x[2] for x in s],[2.0,0.489060])

    def test_wrong_runner_fails(self):
        m={**self.m,"runner":"common"}
        with self.assertRaises(mod.P12PilotError):
            mod.select_same_pilot(m,self.c)

    def test_wrong_channel_plan_fails(self):
        m={**self.m,"cases":[dict(c) for c in self.m["cases"]]}
        m["cases"][0]["args"]={**m["cases"][0]["args"],"channelPlan":"separate"}
        with self.assertRaises(mod.P12PilotError):
            mod.select_same_pilot(m,self.c)

    def test_csv_valid(self):
        path=self.write(self.sample())
        self.assertEqual(len(mod.verify_output(path,mod.select_same_pilot(self.m,self.c),self.c)),2)

    def test_wrong_n_rejected(self):
        rows=self.sample(); rows[1]["path_loss_exponent"]="2.000000"
        path=self.write(rows)
        with self.assertRaisesRegex(mod.P12PilotError,"path_loss_exponent"):
            mod.verify_output(path,mod.select_same_pilot(self.m,self.c),self.c)

    def test_separate_row_rejected(self):
        rows=self.sample();rows[1]["channel_plan"]="separate"
        path=self.write(rows)
        with self.assertRaisesRegex(mod.P12PilotError,"same-channel"):
            mod.verify_output(path,mod.select_same_pilot(self.m,self.c),self.c)

    def test_zero_throughput_rejected(self):
        rows=self.sample();rows[0]["aggregate_throughput_mbps"]="0"
        path=self.write(rows)
        with self.assertRaisesRegex(mod.P12PilotError,"UDP trafik"):
            mod.verify_output(path,mod.select_same_pilot(self.m,self.c),self.c)


if __name__=="__main__":
    unittest.main()
