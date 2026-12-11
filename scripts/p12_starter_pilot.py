#!/usr/bin/env python3
"""P12 instructor-only *same-channel* P0/P1 mini pilot; NOT the 20-run solution.

- Does not implement the student's separate-channel selector or per-BSS KPIs.
- Never alters P12/matrix.json.
- Does not overwrite a different scratch .cc or existing CSV without --overwrite.
- Pins calibration v2/transfer by the instructor-published SHA-256 lock.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import shlex
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

C = 299_792_458.0


class P12PilotError(ValueError):
    pass


def filehash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_calibration(repo: Path):
    calfile = repo / "calibration/outputs/class_calibration_v2.json"
    transferfile = repo / "calibration/outputs/transfer_24_to_5ghz_v2.json"
    lockfile = repo / "calibration/APPROVED_CORE_CALIBRATION_v2.json"
    cal = json.loads(calfile.read_text(encoding="utf-8"))
    lock = json.loads(lockfile.read_text(encoding="utf-8"))
    if cal.get("calibration_id") != "class_calibration_v2" or lock.get("status") != "approved_for_coursework_v2":
        raise P12PilotError("P12 pilotu yalnız eğitmen onaylı v2 ders kalibrasyonunu kullanır")
    if filehash(calfile) != lock.get("sha256") or filehash(transferfile) != lock.get("transfer_sha256"):
        raise P12PilotError("P12 v2 kalibrasyon/aktarım SHA-256 kilidi eşleşmiyor")
    transfer = json.loads(transferfile.read_text(encoding="utf-8"))
    if transfer.get("policy") != "pooled_n_same_across_bands_with_per_band_friis":
        raise P12PilotError("5 GHz aktarım politikası beklenenden farklı")
    return cal


def select_same_pilot(matrix: dict, cal: dict) -> list[tuple[str, str, float]]:
    if matrix.get("project_id") != "P12" or matrix.get("runner") != "specialized":
        raise P12PilotError("Beklenen P12 specialized matrix değil")
    selected = []
    for scenario_id, expected_label, n in (
        ("same-P0", "P0-textbook", float(cal["n_textbook"])),
        ("same-P1", "P1-calibrated", float(cal["n_median"])),
    ):
        matches = [x for x in matrix["cases"] if x["scenario_id"] == scenario_id]
        if len(matches) != 1:
            raise P12PilotError(f"P12 pilot senaryosu bulunamadı/tekrarlı: {scenario_id}")
        args = matches[0]["args"]
        if args.get("channelPlan") != "same" or args.get("modelLabel") != expected_label:
            raise P12PilotError(f"P12 same-channel pilot matrisi değişmiş: {scenario_id}")
        selected.append((scenario_id, expected_label, n))
    return selected


def verify_output(file: Path, scenarios, cal: dict):
    with file.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 2:
        raise P12PilotError(f"P12 pilot iki CSV satırı vermeli; bulunan {len(rows)}")
    ref = 20 * math.log10(4 * math.pi * 5e9 / C)
    for row, (sid, label, n) in zip(rows, scenarios):
        if row["scenario_id"] != sid or row["model_label"] != label or row["project_id"] != "P12":
            raise P12PilotError("P12 pilot kimlik/model kayıtları eşleşmiyor")
        if row.get("channel_plan") != "same":
            raise P12PilotError("P12 starter same-channel kaydı yok")
        for key, expected, tolerance in (
            ("band_ghz", 5.0, 1e-6),
            ("path_loss_exponent", n, 1e-6),
            ("reference_loss_db", ref, 1e-4),
            ("n_sta", 10, 1e-6),
        ):
            if not math.isclose(float(row[key]), expected, abs_tol=tolerance):
                raise P12PilotError(f"{sid}: {key} uygun değil")
        for metric in ("aggregate_throughput_mbps", "pdr_pct", "mean_delay_ms", "jain_fairness"):
            val = float(row[metric])
            if not math.isfinite(val) or val < 0:
                raise P12PilotError(f"{sid}: {metric} geçersiz")
            if metric == "pdr_pct" and val > 100 or metric == "jain_fairness" and val > 1.000001:
                raise P12PilotError(f"{sid}: {metric} fiziksel aralığın dışında")
        if float(row["aggregate_throughput_mbps"]) <= 0:
            raise P12PilotError(f"{sid}: hiç UDP trafik teslim edilmedi; başlangıç ağı kontrol edilmeli")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns3-root", type=Path, required=True)
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--output", type=Path, default=None)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    repo, ns3 = args.repo_root.resolve(), args.ns3_root.resolve()
    output = (args.output or (repo / "results/P12_starter_pilot.csv")).resolve()
    if not (ns3 / "ns3").is_file() or not (ns3 / "scratch").is_dir():
        raise P12PilotError("ns-3.48 kök yolu geçersiz; ./ns3 ve scratch dizini gerekli")
    cal = verify_calibration(repo)
    matrixfile = repo / "projects/P12/matrix.json"
    matrix = json.loads(matrixfile.read_text(encoding="utf-8"))
    scenarios = select_same_pilot(matrix, cal)
    source = repo / "ns3/p12-two-bss-starter.cc"
    dest = ns3 / "scratch/p12-two-bss-starter.cc"
    if not source.is_file():
        raise P12PilotError(f"Starter C++ kaynak dosyası yok: {source}")
    if dest.exists() and filehash(source) != filehash(dest):
        raise P12PilotError("ns-3 scratch P12 kaynak dosyası farklı; öğrenci değişikliği korunuyor. "
                            "Elle karşılaştırmadan üzerine yazmayın.")
    manifest = output.with_suffix(output.suffix + ".manifest.json")
    if (output.exists() or manifest.exists()) and not args.overwrite:
        raise P12PilotError("Önceki P12 pilot çıktısı korunuyor; yenilemek için --overwrite gerekir")
    output.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        shutil.copy2(source, dest)
    subprocess.run(["./ns3", "build", "scratch/p12-two-bss-starter"], cwd=ns3, check=True)

    fd, tmp = tempfile.mkstemp(prefix=".P12_starter.", suffix=".pending.csv", dir=output.parent)
    os.close(fd)
    staged = Path(tmp)
    staged.unlink()
    try:
        for sid, label, n in scenarios:
            # These are the approved frozen P12 baseline values.
            command = (
                f"scratch/p12-two-bss-starter --projectId=P12 --scenarioId={sid} "
                f"--modelLabel={label} --channelPlan=same --standard=ax --bandGHz=5 "
                f"--channelWidthMHz=20 --nSta=10 --distanceM=8 --topology=ring "
                f"--apPlacement=center --rateManager=ideal --dataMode=HeMcs4 "
                f"--referenceLossDb={20 * math.log10(4 * math.pi * 5e9 / C):.6f} "
                f"--pathLossExponent={n:.6f} --txPowerDbm=18 "
                f"--offeredLoadMbpsPerSta=2 --packetSize=1200 --simulationTimeS=10 "
                f"--seed=20261005 --run=1 {shlex.quote(f'--outputCsv={staged}')}"
            )
            print(f"P12 baseline {sid} (n={n:.6f})", flush=True)
            subprocess.run(["./ns3", "run", command, "--no-build"], cwd=ns3, check=True)
        verify_output(staged, scenarios, cal)
        data = {
            "status": "instructor_p12_same_channel_baseline_pass",
            "note": "NOT the full P12 project; separate-channel and per-BSS student work remain open",
            "scenario_ids": [x[0] for x in scenarios],
            "calibration_id": cal["calibration_id"],
            "calibration_sha256": filehash(repo / "calibration/outputs/class_calibration_v2.json"),
            "starter_sha256": filehash(source),
            "matrix_sha256": filehash(matrixfile),
            "raw_csv_sha256": filehash(staged),
            "runs": 2,
        }
        with tempfile.NamedTemporaryFile(
                mode="w", prefix=".P12_manifest.", suffix=".pending.json",
                dir=output.parent, delete=False, encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
            tmpmanifest = Path(fh.name)
        os.replace(staged, output)
        os.replace(tmpmanifest, manifest)
    except Exception:
        print(f"P12 pilot FAIL; kısmi geçici CSV korunmuştur: {staged}", file=sys.stderr)
        raise
    print(f"PASS: iki aynı-kanal P12 P0/P1 baseline koşusu. CSV={output}")
    print("NOT: separate-channel modu ve BSS başına analiz hâlâ öğrencinin görevidir.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (P12PilotError, OSError, ValueError, KeyError, json.JSONDecodeError,
            subprocess.CalledProcessError) as exc:
        print(f"P12 STARTER PILOT FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2)
