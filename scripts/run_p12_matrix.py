#!/usr/bin/env python3
"""P12 student experiment *orchestrator* (no implementation of student assignment).

Accepts the student's private extended C++ source. Runs an initial four-case
smoke (1 run each); then the original frozen four-case x five-run core matrix.
The instructor's C++ starter intentionally fails on separate-channel cases.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

C = 299_792_458.0


class P12RunError(ValueError):
    pass


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def friis(f):
    return 20 * math.log10(4 * math.pi * f * 1e9 / C)


def approved(repo: Path):
    lock = json.loads((repo / "calibration/APPROVED_CORE_CALIBRATION_v2.json").read_text())
    calpath = repo / "calibration/outputs/class_calibration_v2.json"
    transferpath = repo / "calibration/outputs/transfer_24_to_5ghz_v2.json"
    if lock.get("status") != "approved_for_coursework_v2" or lock.get("calibration_id") != "class_calibration_v2":
        raise P12RunError("Yalnız güncel eğitmen onaylı class_calibration_v2 kabul edilir")
    if sha(calpath) != lock.get("sha256") or sha(transferpath) != lock.get("transfer_sha256"):
        raise P12RunError("Kalibrasyon/aktarım SHA-256 bütünlüğü tutarsız")
    c = json.loads(calpath.read_text())
    t = json.loads(transferpath.read_text())
    if t.get("policy") != "pooled_n_same_across_bands_with_per_band_friis":
        raise P12RunError("5 GHz aktarım modeli tutarsız")
    return c, calpath


def build_cases(matrix: dict, cal: dict, smoke: bool):
    if matrix.get("project_id") != "P12" or matrix.get("runner") != "specialized":
        raise P12RunError("Bu sürücü yalnız P12 specialized matrisi içindir")
    if matrix.get("runs") != [1, 2, 3, 4, 5] or len(matrix.get("cases", [])) != 4:
        raise P12RunError("Dondurulmuş P12 matrisi değiştirilmiş")
    expected = [("same-P0", "same", "P0-textbook", "n_textbook"),
                ("same-P1", "same", "P1-calibrated", "n_median"),
                ("separate-P0", "separate", "P0-textbook", "n_textbook"),
                ("separate-P1", "separate", "P1-calibrated", "n_median")]
    base = matrix["base_args"]
    if (base.get("standard") != "ax" or float(base.get("bandGHz", 0)) != 5 or
        int(base.get("channelWidthMHz", 0)) != 20 or
        base.get("referenceLossDb") != "$FRIIS_5"):
        raise P12RunError("P12 5GHz/20MHz Wi-Fi 6/Friis matris politikası değişmiş")
    scenarios = []
    for sid, plan, label, nkey in expected:
        cases = [x for x in matrix["cases"] if x.get("scenario_id") == sid]
        if len(cases) != 1:
            raise P12RunError(f"Senaryo eksik/tekrarlı: {sid}")
        args = {**base, **cases[0]["args"]}
        if args.get("channelPlan") != plan or args.get("modelLabel") != label:
            raise P12RunError(f"Senaryo/kanal planı etiketi yanlış: {sid}")
        args["pathLossExponent"] = cal[nkey]
        args["referenceLossDb"] = round(friis(5.0), 6)
        scenarios.append((sid, label, plan, args))
    runs = [1] if smoke else matrix["runs"]
    return [(sid, label, plan, run, args) for sid, label, plan, args in scenarios for run in runs]


def validate(csv_path: Path, jobs):
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != len(jobs):
        raise P12RunError(f"P12 CSV satır sayısı {len(rows)}; beklenen {len(jobs)}")
    seen = set()
    wanted = {(s, str(run)) for s, _, _, run, _ in jobs}
    for row in rows:
        key = (row.get("scenario_id"), row.get("run"))
        if key not in wanted or key in seen:
            raise P12RunError(f"Senaryo/tekrar kimliği fazla veya tekrarlı: {key}")
        seen.add(key)
        sid, label, plan, run, args = next(x for x in jobs if x[0] == key[0] and str(x[3]) == key[1])
        if (row.get("project_id") != "P12" or row.get("model_label") != label or
            row.get("channel_plan") != plan):
            raise P12RunError(f"Model veya channel_plan CSV etiketi yanlış: {sid}")
        for keyname, expected, tolerance in (
            ("band_ghz", 5, 1e-6),
            ("path_loss_exponent", float(args["pathLossExponent"]), 2e-6),
            ("reference_loss_db", friis(5), 1e-4),
            ("n_sta", float(args["nSta"]), 1e-6),
        ):
            if not math.isclose(float(row[keyname]), expected, abs_tol=tolerance):
                raise P12RunError(f"{sid}: {keyname} beklenenden farklı")
        for metric in ("aggregate_throughput_mbps", "pdr_pct", "mean_delay_ms", "jain_fairness"):
            v = float(row[metric])
            if not math.isfinite(v) or v < 0 or (
                metric == "pdr_pct" and v > 100.000001) or (
                metric == "jain_fairness" and v > 1.000001):
                raise P12RunError(f"{sid}: KPI aralık kontrolü başarısız: {metric}")
        if float(row["aggregate_throughput_mbps"]) == 0:
            raise P12RunError(f"{sid}: sıfır UDP throughput; association/traffic kontrol edin")
    if seen != wanted:
        raise P12RunError("Eksik P12 sonuç kimliği")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns3-root", type=Path, required=True)
    ap.add_argument("--student-source", type=Path, required=True,
                    help="Private repoda geliştirdiğiniz P12 C++ programı")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true", help="4 senaryo × 1 tekrar")
    mode.add_argument("--full", action="store_true", help="4 senaryo × 5 tekrar")
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--overwrite", action="store_true")
    opts = ap.parse_args()
    repo, ns3 = opts.repo_root.resolve(), opts.ns3_root.resolve()
    source = opts.student_source.resolve()
    if not source.is_file() or source.suffix != ".cc":
        raise P12RunError("Öğrenci C++ kaynak dosyası bulunamadı")
    if sha(source) == sha(repo / "ns3/p12-two-bss-starter.cc"):
        raise P12RunError("Öğrenci kaynak dosyası minimum starter ile aynı; "
                          "separate channel plan ve analiz görevini önce geliştirin")
    if not (ns3 / "ns3").is_file() or not (ns3 / "scratch").is_dir():
        raise P12RunError("ns-3.48 ./ns3 ve scratch bulunamadı")
    cal, calpath = approved(repo)
    matrixpath = repo / "projects/P12/matrix.json"
    matrix = json.loads(matrixpath.read_text(encoding="utf-8"))
    jobs = build_cases(matrix, cal, smoke=opts.smoke)
    mode_label = "smoke" if opts.smoke else "raw"
    output = repo / "results" / f"P12_student_{mode_label}.csv"
    manifest = output.with_suffix(output.suffix + ".manifest.json")
    pilot_manifest = (repo / "results/P12_student_smoke.csv.manifest.json")
    if opts.full:
        if not pilot_manifest.is_file():
            raise P12RunError("Önce --smoke PASS gerekli; kayıt bulunamadı")
        pilot = json.loads(pilot_manifest.read_text())
        if (pilot.get("status") != "complete" or pilot.get("run_count") != 4 or
            pilot.get("student_source_sha256") != sha(source) or
            pilot.get("calibration_sha256") != sha(calpath) or
            pilot.get("matrix_sha256") != sha(matrixpath)):
            raise P12RunError("Pilot kaynak/kalibrasyon/matris hash'i farklı; --smoke tekrar gerekli")
    if (output.exists() or manifest.exists()) and not opts.overwrite:
        raise P12RunError("Eski P12 sonucu korunuyor; bilinçli yeniden koşu için --overwrite")
    target = ns3 / "scratch/p12-student.cc"
    if target.exists() and sha(target) != sha(source):
        raise P12RunError("ns-3 scratch/p12-student.cc farklı; otomatik silinmez/ezilmez")
    if not target.exists():
        shutil.copy2(source, target)
    subprocess.run(["./ns3", "build", "scratch/p12-student"], cwd=ns3, check=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".P12_student.", suffix=".pending.csv", dir=output.parent)
    os.close(fd)
    staging = Path(temp)
    staging.unlink()
    try:
        for sid, label, plan, run, args in jobs:
            cli = dict(args)
            cli.update(projectId="P12", scenarioId=sid, modelLabel=label,
                       seed=20261005, run=run, outputCsv=str(staging))
            spec = shlex.join(["scratch/p12-student"] + [f"--{k}={v}" for k, v in cli.items()])
            print(f"[P12 {mode_label}] {sid} run={run}", flush=True)
            subprocess.run(["./ns3", "run", spec, "--no-build"], cwd=ns3, check=True)
        validate(staging, jobs)
        evidence = {
            "schema": "P12-student-run-1", "project_id": "P12", "status": "complete",
            "mode": mode_label, "run_count": len(jobs),
            "student_source_sha256": sha(source),
            "calibration_sha256": sha(calpath), "matrix_sha256": sha(matrixpath),
            "raw_sha256": sha(staging),
            "warning": "CSV checks do not prove physical channel separation or association; independent student mechanism tests required"
        }
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=output.parent,
                prefix=".P12_manifest.",suffix=".pending.json",delete=False) as f:
            json.dump(evidence, f, indent=2, ensure_ascii=False)
            f.write("\n")
            tmpmanifest = Path(f.name)
        os.replace(staging, output)
        os.replace(tmpmanifest, manifest)
    except Exception:
        print(f"INCOMPLETE: partial staging remains {staging}", file=sys.stderr)
        raise
    print(f"PASS: {len(jobs)} P12 student simulation results; CSV={output}")
    print("Students MUST separately prove actual same/separate PHY channel settings, "
          "BSSID association and per-BSS KPI aggregation.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (P12RunError, OSError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"P12 STUDENT RUN FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2)
