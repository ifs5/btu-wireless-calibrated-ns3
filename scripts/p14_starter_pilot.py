#!/usr/bin/env python3
"""P14 instructor minimum-starter pilot: lightBE P0/P1 only.

This pilot validates a QoS-capable AP/STA topology and two logical
UDP families. It does NOT validate ToS->AC, heavy BE load or per-class
metrics, all of which remain the student's development assignment.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

C = 299_792_458.0


class P14PilotError(ValueError):
    pass


def sha256(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def friis5() -> float:
    return 20 * math.log10(4 * math.pi * 5e9 / C)


def approved_calibration(repo: Path) -> dict:
    calfile = repo / "calibration/outputs/class_calibration_v2.json"
    transferfile = repo / "calibration/outputs/transfer_24_to_5ghz_v2.json"
    lockfile = repo / "calibration/APPROVED_CORE_CALIBRATION_v2.json"
    cal = json.loads(calfile.read_text(encoding="utf-8"))
    transfer = json.loads(transferfile.read_text(encoding="utf-8"))
    lock = json.loads(lockfile.read_text(encoding="utf-8"))
    if (cal.get("calibration_id") != "class_calibration_v2"
            or lock.get("status") != "approved_for_coursework_v2"
            or lock.get("calibration_id") != "class_calibration_v2"):
        raise P14PilotError("P14 için onaylı class_calibration_v2 bulunamadı")
    if sha256(calfile) != lock.get("sha256") or sha256(transferfile) != lock.get("transfer_sha256"):
        raise P14PilotError("Kalibrasyon ve/veya aktarım SHA-256 kilidi yanlış")
    if transfer.get("policy") != "pooled_n_same_across_bands_with_per_band_friis":
        raise P14PilotError("P14 ders kalibrasyonu transfer politikası tanınmıyor")
    return cal


def select_light_cases(matrix: dict, cal: dict):
    if matrix.get("project_id") != "P14" or matrix.get("runner") != "specialized":
        raise P14PilotError("Beklenen P14 specialized matris değil")
    if matrix.get("base_args", {}).get("referenceLossDb") != "$FRIIS_5":
        raise P14PilotError("P14 5 GHz referans kaybı placeholder tutarsız")
    selected = []
    for sid, label, key in (
        ("lightBE-P0", "P0-textbook", "n_textbook"),
        ("lightBE-P1", "P1-calibrated", "n_median"),
    ):
        cases = [c for c in matrix.get("cases", []) if c.get("scenario_id") == sid]
        if len(cases) != 1:
            raise P14PilotError(f"Pilot case eksik/tekrarlı: {sid}")
        opts = cases[0]["args"]
        if opts.get("trafficMix") != "lightBE" or opts.get("modelLabel") != label:
            raise P14PilotError(f"P14 lightBE case tutarsız: {sid}")
        selected.append((sid, label, float(cal[key])))
    return selected


def validate_pilot(file: Path, cases, cal: dict):
    with file.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) != 2:
        raise P14PilotError(f"P14 pilot 2 sonuç satırı vermeli, bulunan {len(rows)}")
    for row, (sid, label, n) in zip(rows, cases):
        if (row.get("project_id") != "P14" or row.get("scenario_id") != sid
                or row.get("model_label") != label or row.get("traffic_mix") != "lightBE"):
            raise P14PilotError(f"P14 pilot kimliği/traffic mix yanlış: {sid}")
        if row.get("qos_supported") != "1" or row.get("logical_voice_stas") != "5" or row.get("logical_be_stas") != "5":
            raise P14PilotError("QoS MAC veya iki mantıksal trafik ailesi kanıtı eksik")
        for key, expected, tolerance in (
            ("band_ghz", 5, 1e-6),
            ("path_loss_exponent", n, 1e-6),
            ("reference_loss_db", friis5(), 1e-4),
            ("n_sta", 10, 1e-6),
        ):
            if not math.isclose(float(row[key]), expected, abs_tol=tolerance):
                raise P14PilotError(f"{sid}: {key} beklenen değerden farklı")
        for metric in ("aggregate_throughput_mbps", "pdr_pct", "mean_delay_ms", "jain_fairness"):
            value = float(row[metric])
            if (not math.isfinite(value) or value < 0
                    or (metric == "pdr_pct" and value > 100.000001)
                    or (metric == "jain_fairness" and value > 1.000001)):
                raise P14PilotError(f"{sid}: {metric} geçersiz")
        if float(row["aggregate_throughput_mbps"]) <= 0:
            raise P14PilotError(f"{sid}: UDP trafiği teslim edilmedi")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ns3-root", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--output", type=Path, default=None)
    p.add_argument("--overwrite", action="store_true")
    args = p.parse_args()

    repo, ns3 = args.repo_root.resolve(), args.ns3_root.resolve()
    output = (args.output or repo / "results/P14_starter_pilot.csv").resolve()
    if not (ns3 / "ns3").is_file() or not (ns3 / "scratch").is_dir():
        raise P14PilotError("ns-3.48 kökünde ./ns3 ve scratch dizini bulunamadı")
    cal = approved_calibration(repo)
    matrixpath = repo / "projects/P14/matrix.json"
    cases = select_light_cases(json.loads(matrixpath.read_text(encoding="utf-8")), cal)
    source = repo / "ns3/p14-qos-starter.cc"
    destination = ns3 / "scratch/p14-qos-starter.cc"
    if not source.is_file():
        raise P14PilotError("Eğitmen P14 minimum C++ kaynağı bulunamadı")
    if destination.exists() and sha256(destination) != sha256(source):
        raise P14PilotError("ns-3 scratch P14 kaynağı farklı; öğrenci kodunu otomatik ezmeyeceğiz")
    manifest = output.with_suffix(output.suffix + ".manifest.json")
    if (output.exists() or manifest.exists()) and not args.overwrite:
        raise P14PilotError("P14 pilot kaydı zaten mevcut; sadece bilinçli --overwrite ile yenileyin")
    output.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        shutil.copy2(source, destination)
    subprocess.run(["./ns3", "build", "scratch/p14-qos-starter"], cwd=ns3, check=True)

    fd, name = tempfile.mkstemp(prefix=".P14_starter.", suffix=".pending.csv", dir=output.parent)
    os.close(fd)
    staged = Path(name)
    staged.unlink()
    try:
        for sid, label, n in cases:
            command = (
                f"scratch/p14-qos-starter --projectId=P14 --scenarioId={sid} "
                f"--modelLabel={label} --trafficMix=lightBE --standard=ax "
                f"--bandGHz=5 --channelWidthMHz=20 --nSta=10 --distanceM=8 "
                f"--referenceLossDb={friis5():.6f} --pathLossExponent={n:.6f} "
                f"--topology=ring --apPlacement=center --rateManager=ideal --dataMode=HeMcs4 "
                f"--txPowerDbm=18 --offeredLoadMbpsPerSta=2 --packetSize=1200 "
                f"--simulationTimeS=10 --seed=20261005 --run=1 "
                f"{shlex.quote('--outputCsv=' + str(staged))}"
            )
            print(f"P14 instructor lightBE pilot {sid} n={n:.6f}", flush=True)
            subprocess.run(["./ns3", "run", command, "--no-build"], cwd=ns3, check=True)
        validate_pilot(staged, cases, cal)
        info = {
            "status": "instructor_p14_lightbe_baseline_pass",
            "note": "NOT full P14; ToS/AC, heavyBE and per-class metrics are student work",
            "scenarios": [sid for sid, _, _ in cases],
            "run_count": 2,
            "calibration_id": cal["calibration_id"],
            "calibration_sha256": sha256(repo / "calibration/outputs/class_calibration_v2.json"),
            "matrix_sha256": sha256(matrixpath),
            "starter_sha256": sha256(source),
            "raw_csv_sha256": sha256(staged),
        }
        with tempfile.NamedTemporaryFile(mode="w", prefix=".P14_manifest.",
                                         suffix=".pending.json", dir=output.parent,
                                         delete=False, encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
            f.write("\n")
            tmpmanifest = Path(f.name)
        os.replace(staged, output)
        os.replace(tmpmanifest, manifest)
    except Exception:
        print(f"P14 incomplete staged CSV preserved: {staged}", file=sys.stderr)
        raise
    print(f"PASS: 2 P14 instructor lightBE P0/P1 runs; output={output}")
    print("Student must implement actual ToS/AC, BE trafficMix and per-class metrics")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (P14PilotError, OSError, KeyError, ValueError,
            json.JSONDecodeError, subprocess.CalledProcessError) as error:
        print(f"P14 STARTER PILOT FAILED: {error}", file=sys.stderr)
        raise SystemExit(2)
