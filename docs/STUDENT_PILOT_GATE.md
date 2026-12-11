# Öğrenciler için pilot doğrulaması ve deneylere geçiş — 11 Aralık 2026

**YENİ KARAR:** Ortak ns-3 starter'ı kullanan **P01, P02, P04, P05, P06, P07, P08, P09, P10, P11, P13, P16** grupları eğitmenin merkezî compile/smoke-test kapanışını **beklemeyecek**. Kendi ns-3.48 ortamlarında başarılı küçük **P0/P1 pilot testi** tamamlandığında tam zorunlu matrisi çalıştırabilirler.

Öğrenci pilotu yalnız o grubun kullandığı ortamı ve seçilen en küçük senaryoyu doğrular. Bütün mekanizmaların doğruluğunu, tüm 50/80 koşuların sonucu veya öğrenciye ait yazılım geliştirme görevinin tamamlandığını **kanıtlamaz**.

## A. Başlamadan önce

1. Bu public repodaki **güncel kodu** alın; kendi private repo değişikliklerinizi silmeyin. Starter commit SHA'nızı not edin.
2. ns-3 **3.48** ile ortamı derleyin. Ders için `calibration/outputs/class_calibration_v2.json` kullanın; v1 veya sentetik örnek dosyasını kullanmayın.
3. Asıl proje matrisi `projects/Pxx/matrix.json` **değiştirilmeyecek**. Pilot aracı matrisi yalnızca geçici kopyalayacak.
4. Komutları, public starter repo kökünde; ns-3 yolu kendinize göre düzenleyerek çalıştırın.

## B. Tek komutla P06 pilotu

```bash
python3 scripts/student_pilot.py --project P06 --ns3-root /path/to/ns-3.48
```

Bu işlem P06 için **2 metre P0 (n=2)** ve **2 metre P1 (n=0.489060)** olmak üzere **iki gerçek ns-3 koşusu** çalıştırır. P09'un pilotu **iki bantta dört koşu** içerir. Diğer ortak projelerde ilk eşleştirilmiş P0/P1 koşulları kullanılır.

Kendi proje kodunuzu kullanıyorsanız, bu aracın public starter'ı otomatik kopyalama davranışını ve ns-3 `scratch/` kaynak çatışması korumasını inceleyin. Öğrenci katkısının testini bu pilotun yerine koymayın.

Aracın oluşturduğu kayıtlar:

- `results/P06_pilot.csv`: ham pilot koşuları.
- `results/P06_pilot.csv.manifest.json`: kullanılan kalibrasyon/matrix/starter SHA-256 değerleri ve tamamlanma bilgisi.
- `results/P06_pilot_check.json`: koşuların **PASS** olup olmadığı ve denetlenen senaryo kimlikleri.

Pilot, P0/P1 model etiketlerini, `path_loss_exponent` değerlerini, bandı, mesafeyi, frekansa uygun 1 m Friis kaybını, pozitif/toplam KPI alanlarını, tekrar sayısını ve CSV kimliklerini denetler. Başarısızsa konsolda **PILOT FAILED** görülür; tam matrise geçmeyin. Eski pilot sonuçları izinsiz silinmez. Aynı pilotu bilinçli yeniden yapmak için `--overwrite` kullanılır.

**P06 pilot kontrol değerleri:** `band_ghz=5.0`, `distance_m=2`, `reference_loss_db≈46.427183`, `P0 n=2.0`, `P1 n=0.489060`. Bu 5 GHz ölçümünden elde edilmiş n değil, ders için kabul edilen bantlar arası ortak n varsayımıdır.

## C. PASS sonrasında tam core run

P06 için **değiştirilmemiş 50 koşuluk** matris:

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json
```

Başka ortak proje için `P06` yerine kendi `Pxx` kodunuzu kullanın. P05'in core'u 80, P06'nın 50 koşudur. Tam sonuçtan sonra:

```bash
python3 scripts/validate_results.py results/P06_raw.csv
python3 scripts/aggregate_results.py results/P06_raw.csv --output results/P06_summary.csv
```

Üretilen ham CSV ve manifesti koruyun. `--overwrite`, yalnız **mevcut sonuçları bilinçli yeniden üretmek** için kullanılmalıdır; eski çıktıyı koruma davranışını devre dışı bırakır. `--resume` yoktur.

## D. Takılınca ne yapmalı?

Pilot PASS değilse **50 koşuyu başlatmayın**. Hata mesajını, kullandığınız repo commit'ini, ns-3 sürümünü ve iki pilotun çıktı/manifest durumunu Yusuf'a veya ders sorumlusuna iletin. Ortak problem varsa eğitmen düzeltmesi yapılır; o sırada öğrenciler proje analiz/test koduna devam edebilir.

P03/P12/P14/P15 için **bu ortak pilot uygulanmaz**. Bu projeler özel starter ve protokol doğrulaması gerektirir. Öğrenci bunların minik örneğini kendi başına doğrulasa bile özel starter kapsamı konusunda eğitmenle iletişim kurulmalıdır.

## E. Pedagojik görev değişmedi

Pilot ve tam runner, otomasyon altyapısıdır. **Başarılı 50 run tek başına proje teslimi değildir.** Her grubun [STUDENT_TASKS.md](../projects/P06/STUDENT_TASKS.md) gibi kendi Pxx görev belgesindeki kod değişikliği, otomatik kabul testi, grafik, açıklama ve `AI_USAGE.md` yükümlülükleri sürer.

**Not:** GitHub'da güncel pilot aracı ve Python testleri sağlanmıştır; eğitmenin bağımsız gerçek ns-3.48 sistemi üzerinde merkezi P01 smoke-test hâlâ doğrulanmamıştır. Bu durum öğrencinin kendi ortamında PASS alması halinde bekleme nedeni değildir.
