# ns-3.48 ortamı ve öğrenci pilotu (11 Aralık 2026)

**Ortak hedef:** ns-3.48 (Linux/Ubuntu önerilir), Python 3.10+. Projelerde `class_calibration_v2.json` kullanılır; v1 ve sentetik demo geçersizdir.

1. ns-3.48 kaynak kodunu resmî ns-3 dağıtımından kurun; `./ns3` ve `scratch/` klasörünün bulunduğunu doğrulayın.
2. Bir resmî ns-3 Wi-Fi örneğinin çalıştığını kontrol edin.
3. Bu repo kökünde P06 örneği için `--dry-run` yapın:

```bash
python3 scripts/run_matrix.py --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json --dry-run
```

4. **Kendi ortamınızda P0/P1 pilotu:** eğitmenin merkezî onayını **beklemeden** aşağıdaki komutu çalıştırın:

```bash
python3 scripts/student_pilot.py --ns3-root /path/to/ns-3.48 --project P06
```

5. Pilot **PASS** ise [güncel yönergede](../docs/STUDENT_PILOT_GATE.md) gösterilen tam 50 koşuya geçin. Kod derlenmiş fakat pilot FAIL ise **tam kampanyayı başlatmayın**, hata çıktısını paylaşın.
6. P03, P12, P14, P15 için bu ortak script geçerli değildir; [özel starter yönergesine](../docs/ADVANCED_STARTERS.md) bakın.

**Kaynak güvenliği:** ns-3 `scratch/` altındaki farklı içerikli C++ dosyası otomatik ezilmez. Önceden üretilmiş CSV/manifest otomatik silinmez. Gerçek çalışmada kalibrasyon ve aktarım SHA-256 kilidi doğrulanır; dry-run bunu doğrulamaz.

**Tekrarlanabilirlik:** Private repo'nuzda starter commit SHA, ns-3 sürümü, JSON sürümü ve SHA-256, core matrix, seed/run ve çalıştırma komutlarını kaydedin.
