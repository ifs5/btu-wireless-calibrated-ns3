#!/usr/bin/env python3
"""P14 student-only orchestration for frozen four-scenario EDCA coursework.

Not a solution: students supply their OWN extended ns-3 C++ program which
must actually assign ACs, vary ONLY BE load and report per-class metrics.
The instructor's lightBE-only starter cannot pass the four-case smoke.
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
CLASS_FIELDS = (
    "voice_throughput_mbps", "be_throughput_mbps",
    "voice_pdr_pct", "be_pdr_pct",
    "voice_mean_delay_ms", "be_mean_delay_ms",
    "voice_load_mbps_per_sta", "be_load_mbps_per_sta",
    "voice_tx_packets", "be_tx_packets", "voice_rx_packets", "be_rx_packets",
)


class P14RunError(ValueError):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def friis5() -> float:
    return 20 * math.log10(4 * math.pi * 5e9 / C)


def approved(repo: Path):
    lock = json.loads((repo / "calibration/APPROVED_CORE_CALIBRATION_v2.json").read_text(encoding="utf-8"))
    calfile = repo / "calibration/outputs/class_calibration_v2.json"
    transferfile = repo / "calibration/outputs/transfer_24_to_5ghz_v2.json"
    if (lock.get("status") != "approved_for_coursework_v2" or
        lock.get("calibration_id") != "class_calibration_v2" or
        sha256(calfile) != lock.get("sha256") or
        sha256(transferfile) != lock.get("transfer_sha256")):
        raise P14RunError("P14 yalnız onaylı v2 kalibrasyon ve aktarım SHA-256 kilidiyle çalışır")
    cal = json.loads(calfile.read_text(encoding="utf-8"))
    transfer = json.loads(transferfile.read_text(encoding="utf-8"))
    if (cal.get("calibration_id") != "class_calibration_v2" or
        transfer.get("policy") != "pooled_n_same_across_bands_with_per_band_friis"):
        raise P14RunError("v2 ders parametreleri tutarsız")
    return cal, calfile


def plan(matrix: dict, cal: dict, smoke: bool):
    if matrix.get("project_id") != "P14" or matrix.get("runner") != "specialized":
        raise P14RunError("Yalnız frozen P14 specialized matrix kullanılabilir")
    if matrix.get("runs") != [1, 2, 3, 4, 5] or len(matrix.get("cases", [])) != 4:
        raise P14RunError("P14 zorunlu deney matrisi değiştirilmiş")
    base = matrix["base_args"]
    if (base.get("standard") != "ax" or float(base.get("bandGHz", -1)) != 5 or
        base.get("referenceLossDb") != "$FRIIS_5" or
        int(base.get("channelWidthMHz", -1)) != 20 or
        int(base.get("nSta", -1)) != 10):
        raise P14RunError("P14 5 GHz Wi-Fi 6 20MHz 10 STA modeli değiştirilmiş")
    selected = []
    for sid, mix, label, key in (
        ("lightBE-P0", "lightBE", "P0-textbook", "n_textbook"),
        ("lightBE-P1", "lightBE", "P1-calibrated", "n_median"),
        ("heavyBE-P0", "heavyBE", "P0-textbook", "n_textbook"),
        ("heavyBE-P1", "heavyBE", "P1-calibrated", "n_median"),
    ):
        matching = [case for case in matrix["cases"] if case.get("scenario_id") == sid]
        if len(matching) != 1:
            raise P14RunError(f"Özgün P14 senaryo eksik/tekrarlı: {sid}")
        options = matching[0]["args"]
        if options.get("trafficMix") != mix or options.get("modelLabel") != label:
            raise P14RunError(f"Senaryo parametreleri tutarsız: {sid}")
        params = {**base, **options}
        params["referenceLossDb"] = round(friis5(), 6)
        params["pathLossExponent"] = float(cal[key])
        selected.append((sid, mix, label, params))
    repeat = [1] if smoke else matrix["runs"]
    return [(sid, mix, label, run, opts)
            for sid, mix, label, opts in selected for run in repeat]


def verify_csv(path: Path, jobs):
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != len(jobs):
        raise P14RunError(f"P14 CSV {len(rows)} satır; beklenen {len(jobs)}")
    wanted = {(sid, str(run)) for sid, _, _, run, _ in jobs}
    indexed = {(row.get("scenario_id"), row.get("run")): row for row in rows}
    if set(indexed) != wanted or len(indexed) != len(rows):
        raise P14RunError("P14 senaryo/run kimliği eksik, fazla ya da tekrarlı")
    output_by_mix = {"lightBE": [], "heavyBE": []}
    for sid, mix, label, run, opts in jobs:
        row = indexed[(sid, str(run))]
        if (row.get("project_id") != "P14" or row.get("traffic_mix") != mix or
            row.get("model_label") != label or row.get("qos_supported") != "1"):
            raise P14RunError(f"{sid}: QoS/model/mix etiketi tutarsız")
        if row.get("logical_voice_stas") != "5" or row.get("logical_be_stas") != "5":
            raise P14RunError(f"{sid}: 5+5 trafik sınıfı tutarsız")
        for key, expected, tol in (
            ("band_ghz", 5, 1e-6),
            ("path_loss_exponent", float(opts["pathLossExponent"]), 2e-6),
            ("reference_loss_db", friis5(), 1e-4),
            ("n_sta", 10, 1e-6),
        ):
            try:
                val = float(row[key])
            except (KeyError, ValueError, TypeError) as error:
                raise P14RunError(f"Zorunlu P14 alanı eksik: {key}") from error
            if not math.isclose(val, expected, abs_tol=tol):
                raise P14RunError(f"{sid}: {key} yanlış")
        for metric in (
            "aggregate_throughput_mbps", "pdr_pct", "mean_delay_ms", "jain_fairness",
            *CLASS_FIELDS,
        ):
            try:
                val = float(row[metric])
            except (KeyError, ValueError, TypeError) as error:
                raise P14RunError(f"Öğrencinin per-class alanı eksik/geçersiz: {metric}") from error
            if (not math.isfinite(val) or val < 0 or
                (metric.endswith("_pct") and val > 100.000001) or
                (metric == "jain_fairness" and val > 1.000001)):
                raise P14RunError(f"{sid}: {metric} aralık hatası")
        if float(row["aggregate_throughput_mbps"]) <= 0:
            raise P14RunError(f"{sid}: toplam UDP alımı yok")
        tp = float(row["voice_throughput_mbps"]) + float(row["be_throughput_mbps"])
        if not math.isclose(tp, float(row["aggregate_throughput_mbps"]), abs_tol=1e-4):
            raise P14RunError(f"{sid}: voice+BE throughput aggregate ile uyuşmuyor")
        baseline_load = float(opts["offeredLoadMbpsPerSta"])
        voice_load = float(row["voice_load_mbps_per_sta"])
        be_load = float(row["be_load_mbps_per_sta"])
        if not math.isclose(voice_load, baseline_load, abs_tol=1e-6):
            raise P14RunError(f"{sid}: voice load frozen offeredLoadMbpsPerSta={baseline_load} sabit kalmalı")
        if mix == "lightBE" and not math.isclose(be_load, baseline_load, abs_tol=1e-6):
            raise P14RunError(f"{sid}: lightBE offered load frozen {baseline_load} Mbps/STA olmalı")
        if be_load <= 0:
            raise P14RunError(f"{sid}: BE yükü pozitif olmalı")
        for prefix in ("voice", "be"):
            if float(row[f"{prefix}_rx_packets"]) > float(row[f"{prefix}_tx_packets"]) + 1e-9:
                raise P14RunError(f"{sid}: rx packets > tx packets")
            if float(row[f"{prefix}_tx_packets"]) > 0:
                estimated = 100 * float(row[f"{prefix}_rx_packets"]) / float(row[f"{prefix}_tx_packets"])
                if not math.isclose(estimated, float(row[f"{prefix}_pdr_pct"]), abs_tol=0.02):
                    raise P14RunError(f"{sid}: {prefix} PDR sayaçlarla tutarsız")
        output_by_mix[mix].append(row)
    # Both propagation models and all repeated runs must preserve voice load.
    voice_loads = {round(float(r["voice_load_mbps_per_sta"]), 6)
                   for mix in output_by_mix.values() for r in mix}
    light_be = {round(float(r["be_load_mbps_per_sta"]), 6) for r in output_by_mix["lightBE"]}
    heavy_be = {round(float(r["be_load_mbps_per_sta"]), 6) for r in output_by_mix["heavyBE"]}
    if len(voice_loads) != 1 or len(light_be) != 1 or len(heavy_be) != 1:
        raise P14RunError("Sabit koşullarda uygulama offered-load parametresi değişmemeli")
    if not next(iter(heavy_be)) > next(iter(light_be)):
        raise P14RunError("heavyBE gerçekten lightBE'den daha yüksek BE offered load içermeli")
    # CSV-based checks are necessary, not sufficient proof of EDCA MAC queue selection.
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns3-root", type=Path, required=True)
    ap.add_argument("--student-source", type=Path, required=True,
                    help="Private repoda geliştirdiğiniz p14-implementation.cc")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--full", action="store_true")
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    repo, ns3 = args.repo_root.resolve(), args.ns3_root.resolve()
    source = args.student_source.resolve()
    if not source.is_file() or source.suffix != ".cc":
        raise P14RunError("Private öğrenci C++ kaynak dosyası bulunamadı")
    if sha256(source) == sha256(repo / "ns3/p14-qos-starter.cc"):
        raise P14RunError("P14 öğrenci kaynağı minimum eğitmen starter'ının aynısı; "
                          "önce ToS/AC, heavy BE ve class-metrics işlevini geliştirin")
    if not (ns3 / "ns3").is_file() or not (ns3 / "scratch").is_dir():
        raise P14RunError("ns-3.48 yolu geçersiz")
    cal, calfile = approved(repo)
    matrixfile = repo / "projects/P14/matrix.json"
    jobs = plan(json.loads(matrixfile.read_text()), cal, smoke=args.smoke)
    mode_name = "smoke" if args.smoke else "raw"
    output = repo / "results" / f"P14_student_{mode_name}.csv"
    manifest = output.with_suffix(output.suffix + ".manifest.json")
    pilot_manifest = repo / "results/P14_student_smoke.csv.manifest.json"
    if args.full:
        if not pilot_manifest.is_file():
            raise P14RunError("P14 tam 20 koşudan önce 4-senaryo smoke PASS olmalı")
        evidence = json.loads(pilot_manifest.read_text())
        if (evidence.get("status") != "complete" or evidence.get("run_count") != 4 or
            evidence.get("student_source_sha256") != sha256(source) or
            evidence.get("calibration_sha256") != sha256(calfile) or
            evidence.get("matrix_sha256") != sha256(matrixfile)):
            raise P14RunError("P14 öğrenci kaynak/kalibrasyon/matris eski pilotla eşleşmiyor")
    if (output.exists() or manifest.exists()) and not args.overwrite:
        raise P14RunError("Mevcut öğrenci deney sonuçları korunuyor; --overwrite açık gerekli")
    destination = ns3 / "scratch/p14-student.cc"
    if destination.exists() and sha256(destination) != sha256(source):
        raise P14RunError("scratch/p14-student.cc öğrenci kaynağından farklı, otomatik ezilmeyecek")
    if not destination.exists():
        shutil.copy2(source, destination)
    subprocess.run(["./ns3", "build", "scratch/p14-student"], cwd=ns3, check=True)

    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".P14_student.", suffix=".pending.csv", dir=output.parent)
    os.close(fd)
    staged = Path(tmp)
    staged.unlink()
    try:
        for sid, mix, label, run, options in jobs:
            cli = dict(options)
            cli.update(projectId="P14", scenarioId=sid, modelLabel=label,
                       seed=20261005, run=run, outputCsv=str(staged))
            cmd = shlex.join(["scratch/p14-student"] + [f"--{k}={v}" for k, v in cli.items()])
            print(f"P14 {mode_name}: {sid} run={run}", flush=True)
            subprocess.run(["./ns3", "run", cmd, "--no-build"], cwd=ns3, check=True)
        verify_csv(staged, jobs)
        evidence = {
            "status": "complete", "project_id": "P14", "mode": mode_name,
            "run_count": len(jobs), "student_source_sha256": sha256(source),
            "matrix_sha256": sha256(matrixfile), "calibration_sha256": sha256(calfile),
            "raw_csv_sha256": sha256(staged),
            "warning": "CSV checks do not prove EDCA MAC AC selection; inspect real queue/frame traces in student tests",
        }
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent,
                prefix=".P14_manifest.", suffix=".pending.json", delete=False) as f:
            json.dump(evidence, f, ensure_ascii=False, indent=2)
            f.write("\n")
            temp_manifest = Path(f.name)
        os.replace(staged, output)
        os.replace(temp_manifest, manifest)
    except Exception:
        print(f"P14 incomplete CSV retained for debugging: {staged}", file=sys.stderr)
        raise
    print(f"PASS: {len(jobs)} P14 student simulation rows -> {output}")
    print("EDCA AC mapping and actual queue use MUST be supported by separate student tests")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (P14RunError, OSError, ValueError, KeyError, json.JSONDecodeError,
            subprocess.CalledProcessError) as e:
        print(f"P14 STUDENT RUN FAILED: {e}", file=sys.stderr)
        raise SystemExit(2)
