# Güvenli ns-3 çalıştırıcısı — v2 öğrenci kullanım kılavuzu

**11 Aralık 2026, güncel talimat.** Beş laboratuvar grubunun 125 ölçümünden üretilmiş `class_calibration_v2.json` kullanılır. P0=2; P1=0.489060; P2=0.321420; P3=1.650886. 5 GHz koşullarında ortak n varsayımı, frekansa özel 1 m Friis referans kaybı uygulanır. Bu değerler saha doğrulaması değil **ders simülasyon girdisi**dir. [Kaynak](CLASSROOM_CALIBRATION_V2.md).

## Çalışma izni — merkezî onay beklenmez

P01, P02, P04–P11, P13, P16 grupları, **kendi ns-3.48 ortamlarında P0/P1 pilotu PASS olursa** tam core matrisi çalıştırabilir. Eğitmenin bağımsız smoke-test kapısı açık kalsa da öğrenci beklemek zorunda değil. Özel starter P03/P12/P14/P15 için durum farklı; [pilot yönergesi](STUDENT_PILOT_GATE.md).

## Adım 1 — Dry-run (dosyalara dokunmaz)

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json \
  --dry-run
```

Komutları listeler, **derleme/gerçek koşu yapmaz**. Dry-run, kalibrasyon SHA-256 kilidinin geçtiğinin de kanıtı değildir.

## Adım 2 — P0/P1 gerçek öğrenci pilotu

```bash
python3 scripts/student_pilot.py --project P06 --ns3-root /path/to/ns-3.48
```

Geçici minik matris, P06 için 2 m P0+P1 olmak üzere iki gerçek koşu üretir; **orijinal 50 koşuluk matris değişmez**. P09 için iki bantta dört pilot çalıştırır. Çıktı `results/P06_pilot.csv`, manifest ve `results/P06_pilot_check.json`; **PASS** görülmeden tam core başlatılmaz.

Eski pilot sonuçları korunur. Yeniden pilot çalıştırılacaksa `--overwrite` bilinçli verilir. `scratch/btu-calibrated-wifi.cc` mevcut kaynakla farklıysa runner **otomatik ezmez**.

## Adım 3 — P06 tam 50 koşu (pilot PASS sonrasında)

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json
```

- V2 kalibrasyon SHA-256 ve 2,4→5 GHz teorik aktarım dosyası kilidi, gerçek koşuda kontrol edilir.
- Geçici `.pending.csv` tamamlanmadan final sonuç değiştirilmez.
- Final `results/P06_raw.csv` yanında `results/P06_raw.csv.manifest.json` olur.
- Eski sonuç varsa durur; yalnız yeni tam deney için `--overwrite` açık verilirse değiştirir.
- Kısmi koşu tamamlanmış sayılmaz, `--resume` yoktur.

## Adım 4 — CSV ve analiz

```bash
python3 scripts/validate_results.py results/P06_raw.csv
python3 scripts/aggregate_results.py results/P06_raw.csv --output results/P06_summary.csv
```

Raw CSV/manifest, kullanılan commit/ns-3 sürümü ve analiz kodunu private repo'da koruyun. `validate_results.py` sözdizimi/temel sayı kontrolüdür, doğru fiziksel model veya bütün proje mekanizması testi değildir. Öğrencinin kendi `STUDENT_TASKS.md` programlama ve kabul testleri gereklidir.

## Hata alınırsa

Pilot hatasını ve ns-3 sürümünü ders asistanına gönderin. Merkezî smoke-test henüz tamamlanmamış olabilir; **öğrencinin yerel PASS'i çalışma izni için yeterlidir**. P03/P12/P14/P15 özel asgari başlangıç gerektirir, normal komutlarla çalışmaz.

Eski `calibrated-channel.json` demo dosyası ve tarihsel `class_calibration_v1.json` kullanılmaz. Onay lock dosyası otomatik algılanır: `calibration/APPROVED_CORE_CALIBRATION_v2.json`.
