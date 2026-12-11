"""P14 4-case/20-run orchestration and per-class CSV validation."""
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("run_p14_matrix",ROOT/"scripts/run_p14_matrix.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class P14StudentRunnerTests(unittest.TestCase):
    def setUp(self):
        self.m=json.loads((ROOT/"projects/P14/matrix.json").read_text())
        self.cal={"n_textbook":2.0,"n_median":0.489060}
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root=Path(self.t.name)

    def test_smoke_is_4_cases_and_one_run(self):
        jobs=mod.plan(self.m,self.cal,True)
        self.assertEqual([x[0] for x in jobs],
                         ["lightBE-P0","lightBE-P1","heavyBE-P0","heavyBE-P1"])
        self.assertEqual({x[3] for x in jobs},{1})

    def test_full_is_frozen_20(self):
        jobs=mod.plan(self.m,self.cal,False)
        self.assertEqual(len(jobs),20)
        self.assertEqual({x[3] for x in jobs},{1,2,3,4,5})

    def test_wrong_matrix_band_rejected(self):
        m=json.loads(json.dumps(self.m))
        m["base_args"]["bandGHz"]=2.4
        with self.assertRaises(mod.P14RunError):
            mod.plan(m,self.cal,True)

    def test_tampered_case_mix_rejected(self):
        m=json.loads(json.dumps(self.m))
        m["cases"][2]["args"]["trafficMix"]="lightBE"
        with self.assertRaisesRegex(mod.P14RunError,"tutarsız"):
            mod.plan(m,self.cal,True)

    def fixture(self):
        jobs=mod.plan(self.m,self.cal,True)
        rows=[]
        for sid,mix,label,run,opts in jobs:
            be_load=8 if mix=="heavyBE" else 2
            rows.append({
                "project_id":"P14","scenario_id":sid,"traffic_mix":mix,
                "model_label":label,"run":str(run),"qos_supported":"1",
                "logical_voice_stas":"5","logical_be_stas":"5",
                "band_ghz":"5","n_sta":"10",
                "path_loss_exponent":str(opts["pathLossExponent"]),
                "reference_loss_db":"46.427183",
                "aggregate_throughput_mbps":"8",
                "pdr_pct":"90", "mean_delay_ms":"2", "jain_fairness":"0.91",
                "voice_throughput_mbps":"4.5","be_throughput_mbps":"3.5",
                "voice_pdr_pct":"90","be_pdr_pct":"90",
                "voice_mean_delay_ms":"1.5","be_mean_delay_ms":"2.5",
                "voice_load_mbps_per_sta":"2","be_load_mbps_per_sta":str(be_load),
                "voice_tx_packets":"100","be_tx_packets":"100",
                "voice_rx_packets":"90","be_rx_packets":"90",
            })
        self.file=self.root/"p14.csv"
        self.write(rows)
        return jobs,rows

    def write(self,rows):
        with self.file.open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)

    def test_four_case_student_csv_pass(self):
        jobs,rows=self.fixture()
        self.assertEqual(len(mod.verify_csv(self.file,jobs)),4)

    def test_heavy_without_real_load_increase_fails(self):
        jobs,rows=self.fixture()
        for r in rows:
            r["be_load_mbps_per_sta"]="2"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"heavyBE"):
            mod.verify_csv(self.file,jobs)

    def test_voice_load_change_fails(self):
        jobs,rows=self.fixture()
        rows[-1]["voice_load_mbps_per_sta"]="3"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"voice load"):
            mod.verify_csv(self.file,jobs)

    def test_light_be_baseline_load_changed_fails(self):
        jobs,rows=self.fixture()
        for r in rows:
            if r["traffic_mix"]=="lightBE":
                r["be_load_mbps_per_sta"]="5"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"lightBE offered load"):
            mod.verify_csv(self.file,jobs)

    def test_all_voice_loads_wrong_fails(self):
        jobs,rows=self.fixture()
        for r in rows:
            r["voice_load_mbps_per_sta"]="3"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"voice load"):
            mod.verify_csv(self.file,jobs)

    def test_class_throughput_sum_fails(self):
        jobs,rows=self.fixture()
        rows[0]["be_throughput_mbps"]="3.0"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"aggregate"):
            mod.verify_csv(self.file,jobs)

    def test_class_pdr_incorrect_fails(self):
        jobs,rows=self.fixture()
        rows[0]["voice_pdr_pct"]="80"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"PDR"):
            mod.verify_csv(self.file,jobs)

    def test_missing_class_column_fails(self):
        jobs,rows=self.fixture()
        for r in rows:r.pop("voice_mean_delay_ms")
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"per-class"):
            mod.verify_csv(self.file,jobs)

    def test_wrong_n_rejected(self):
        jobs,rows=self.fixture()
        rows[1]["path_loss_exponent"]="2"
        self.write(rows)
        with self.assertRaisesRegex(mod.P14RunError,"path_loss_exponent"):
            mod.verify_csv(self.file,jobs)


if __name__=="__main__":
    unittest.main()
