"""P14 instructor lightBE P0/P1 pilot: no real ns-3 execution."""
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p14_starter_pilot", ROOT/"scripts/p14_starter_pilot.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class P14StarterTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT/"projects/P14/matrix.json").read_text())
        self.c = {"calibration_id":"class_calibration_v2", "n_textbook":2.0, "n_median":0.489060}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def rows(self):
        result = []
        for p,n in (("P0",2.0),("P1",0.489060)):
            result.append({
                "project_id":"P14", "scenario_id":f"lightBE-{p}",
                "model_label":"P0-textbook" if p=="P0" else "P1-calibrated",
                "band_ghz":"5.000000", "n_sta":"10",
                "path_loss_exponent":str(n),
                "reference_loss_db":"46.427183",
                "traffic_mix":"lightBE","qos_supported":"1",
                "logical_voice_stas":"5","logical_be_stas":"5",
                "aggregate_throughput_mbps":"18.0","pdr_pct":"90",
                "mean_delay_ms":"2.0","jain_fairness":"0.96",
            })
        return result

    def write(self, rows):
        path = self.root/"p14.csv"
        with path.open("w",newline="") as f:
            w = csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        return path

    def test_selects_lightbe_p0_p1_only(self):
        cases = mod.select_light_cases(self.m,self.c)
        self.assertEqual([s[0] for s in cases],["lightBE-P0","lightBE-P1"])
        self.assertEqual([s[2] for s in cases],[2.0,0.48906])

    def test_reject_wrong_starter_matrix(self):
        m = {**self.m, "runner":"common"}
        with self.assertRaises(mod.P14PilotError):
            mod.select_light_cases(m,self.c)

    def test_reject_tampered_traffic_mix(self):
        m = json.loads(json.dumps(self.m))
        m["cases"][0]["args"]["trafficMix"] = "heavyBE"
        with self.assertRaisesRegex(mod.P14PilotError,"lightBE"):
            mod.select_light_cases(m,self.c)

    def test_realistic_csv_pass(self):
        mod.validate_pilot(self.write(self.rows()), mod.select_light_cases(self.m,self.c),self.c)

    def test_wrong_model_n_rejected(self):
        rows=self.rows()
        rows[1]["path_loss_exponent"]="2.0"
        with self.assertRaisesRegex(mod.P14PilotError,"path_loss_exponent"):
            mod.validate_pilot(self.write(rows), mod.select_light_cases(self.m,self.c),self.c)

    def test_missing_qos_flag_rejected(self):
        rows=self.rows()
        rows[0]["qos_supported"]="0"
        with self.assertRaisesRegex(mod.P14PilotError,"QoS"):
            mod.validate_pilot(self.write(rows), mod.select_light_cases(self.m,self.c),self.c)

    def test_zero_aggregate_rejected(self):
        rows=self.rows()
        rows[0]["aggregate_throughput_mbps"]="0"
        with self.assertRaisesRegex(mod.P14PilotError,"UDP"):
            mod.validate_pilot(self.write(rows), mod.select_light_cases(self.m,self.c),self.c)


if __name__ == "__main__":
    unittest.main()
