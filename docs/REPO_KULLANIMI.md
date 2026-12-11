# GitHub repo ve deney yürütme kılavuzu — güncel v2

Bu public GitHub deposu **eğitmen starter ve deney matrislerinin kaynağıdır**. İki kişilik her öğrenci grubu kendi geliştirmelerini **private repo**'sunda saklar; public repoya öğrenci çözümleri eklenmez.

## 1. Kalibrasyon

Beş farklı öğrenci grubundan gelen toplam **125 gözlem** ders için birleştirildi. Yüzdeler gerektiğinde yaklaşık dBm proxy'sine dönüştürüldü. **Güncel tek giriş** `calibration/outputs/class_calibration_v2.json` dosyasıdır.

P0 n=2, P1 n=0.489060, P2 n=0.321420, P3 n=1.650886. 5 GHz referans kaybı 1 m Friis değeridir; sınıf n'sinin bantlar arası aynı kabul edilmesi bir varsayımdır. Eski v1 ve `calibrated-channel.json` simülasyon için kullanılmaz. Öğrenciler yeni ölçüm yapmaz. [Kaynak ve sınırlılıklar](CLASSROOM_CALIBRATION_V2.md).

## 2. Private öğrenci çalışma alanı

Önerilen yapı:

```text
Pxx-team/
├── README.md
├── AI_USAGE.md
├── upstream/starter-version.txt
├── code/
├── config/
├── data/raw/
├── results/raw/
├── results/summary/
├── analysis/
└── figures/
```

Starter Git commit'i ve ns-3 sürümü kaydedilir. Deneyler private alanda yapılır; öğrenci verileri public repoya konmaz. `results/*.csv` public starter `.gitignore` ile dışlanmış olabilir; private repo'da nasıl arşivleneceği bilinçli kararlaştırılmalıdır.

## 3. Proje görevleri

`projects/Pxx/README.md` araştırma sorusunu, `matrix.json` zorunlu dondurulmuş senaryoları, `STUDENT_TASKS.md` ise öğrencinin **kendi kodlama, test ve analiz katkısını** tanımlar. Doğrudan matrix değiştirmeyin; ek deneyleri ayrı tutun.

## 4. Öğrencinin bağımsız devam etme kuralı

**P01/P02/P04–P11/P13/P16** ortak starter projelerinde eğitmenin merkezi compile/smoke-test onayını beklemek **gerekmez**. Öğrencinin kendi ns-3.48 ortamında pilot P0/P1 PASS yeterlidir. [Ayrıntılar](STUDENT_PILOT_GATE.md).

Örneğin P06:

```bash
# 1. Komut planı; dosya değiştirmez
python3 scripts/run_matrix.py --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json --dry-run

# 2. Gerçek iki koşuluk P0/P1 pilotu
python3 scripts/student_pilot.py --ns3-root /path/to/ns-3.48 --project P06

# 3. Yalnız pilot PASS ardından, orijinal 50 koşu
python3 scripts/run_matrix.py --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json

# 4. Veri kontrolü ve istatistik
python3 scripts/validate_results.py results/P06_raw.csv
python3 scripts/aggregate_results.py results/P06_raw.csv \
  --output results/P06_summary.csv
```

Pilot CSV + manifest + `P06_pilot_check.json` saklanır. Raw sonuç elle değiştirilmez. Hata varsa 50 koşuyu başlatmadan asistanla paylaşın.

**P03, P12, P14, P15** özel starter gerektirir ve ortak `student_pilot.py` ile tam koşuya geçemez.

## 5. Kanıt ve son teslim

- Proje boyunca anlamlı commit'ler tutun; commit sayısı tek başına notlandırma ölçütü değildir.
- Raw CSV, manifest, kaynak kod, testler, veri grafikleri ve teknik değerlendirmeleri saklayın.
- AI araçlarını kullandıysanız `AI_USAGE.md` ile beyan edin.
- Final rapor: proje ID, starter commit, ns-3 version, calibration v2, seed/run, core matrix, çalıştırma/grafik komutları ve sınırlılıklar.
- Eğitmenin upstream değişiklikleri geldiğinde private repo değişikliklerinizi koruyarak karşılaştırın; bilimsel/teknik sonuçları etkileyen farklılıkları açıklayın.
