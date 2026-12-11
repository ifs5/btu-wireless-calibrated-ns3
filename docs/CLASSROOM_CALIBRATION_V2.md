# Ortak Ders Kalibrasyonu — 11 Aralık 2026 (v2 — güncel)

**Ders kapsamı:** 2026–2027 Kablosuz Ağlar, 16 ns-3 proje konusu. **Bilimsel makale hedefi yoktur; yeni ölçüm istenmiyor.** Önceki tek-grup v1 yerine bu **beş-grup v2** sürümü kullanılacaktır.

## Beş öğrenci kaynağı

Eğitmenin teyidine göre `Ölçümler.zip` paketindeki beş CSV'nin her biri **beş farklı grubun** teslimidir. Adında `Template` geçen dosya **gerçek G05 verisidir**, örnek şablon değil. G01–G05 dosyaları anonim sıra kimliğidir, öğrencilerin özgün grup kodu olduğu iddia edilmez.

Her kaynaktan 1/2/4/8/12 metre × 5 tekrar olmak üzere 25 gözlem işlendi; toplam 125 gözlem (75 yüzde göstergesi, 50 doğrudan dBm).

| Kaynak | Bant | RSSI kaynağı | n (25 kayıt) | R² |
|---|---|---|---:|---:|
| G01 | bilinmiyor | yüzde→dBm proxy | 0.321420 | 0.6733 |
| G02 | 2,4 GHz | yüzde→dBm proxy | 0.489060 | 0.7723 |
| G03 | 5 GHz | yüzde→dBm proxy, Windows 11 | 0.253877 | 0.4264 |
| G04 | 2,4 GHz | doğrudan dBm | 1.978643 | 0.8736 |
| G05 | 5 GHz | doğrudan dBm | 1.650886 | 0.8925 |

**Yüzdeden dönüşüm:** `RSSI_proxy_dBm = -100 + (SignalQuality% / 2)`. Bu, Windows kalitesini yaklaşık dBm ile eşleştiren **ders amaçlı varsayımdır**; kaynağı belirsiz uygulamalarda gerçek ölçülmüş dBm sayılmaz.

**Kalite sınırları:** G01'in band bilgisi yoktur; G02'de çok sayıda BSSID değişimi kaydedilmiştir; G03'ün RSSI–mesafe regresyon uyumu zayıftır; G04'ün 12 m kayıtlarında kanal değişimi vardır. Bu sürümde hiçbir grup sessizce dışlanmadı: her grup kendi 25 değeriyle fit edildi. Gruplar farklı cihaz, AP ve bantlar kullanmıştır.

## Ortak P0/P1/P2/P3 değerleri

Önce her grup için `RSSI(d)=A-10 n log10(d)` modelinde `n=-slope/10` hesaplandı. Sonra **her grup bir oy** olacak şekilde eşit ağırlıklı medyan ve Excel `QUARTILE.INC` kullanıldı.

| Model | n | Tanım |
|---|---:|---|
| **P0** | **2.000000** | textbook teorik referans |
| **P1** | **0.489060** | beş grup n medyanı |
| **P2** | **0.321420** | beş grup n dağılımının Q1'i |
| **P3** | **1.650886** | beş grup n dağılımının Q3'ü |

Önceki `class_calibration_v1.json`'daki n=2.318706 tek-grup senaryosu **güncel değildir**. Önceki P2/P3 de artık kullanılmayacak. Yeni sonuçların n<1 çıkması dikkat çekicidir; bazı yüzde kaynaklarında sinyalin mesafeyle azalışı zayıftır. Bu model **yalnız ders içi kontrollü senaryo** olarak yorumlanmalıdır.

## 2,4 ve 5 GHz model aktarımı

`PL(d,f)=PL(1m,f)+10 n log10(d/1m)`.

- `PL(1m,2.4GHz)=40.052008 dB` (Friis)
- `PL(1m,5GHz)=46.427183 dB` (Friis)
- Teorik fark `6.375175 dB`.

**Varsayım:** Beş gruptan elde edilen karma-bant sınıf n değerleri 2,4 ve 5 GHz'de aynı kabul edilir; 1 m Friis referans kaybı frekansa göre değişir. Bu, gerçek 5 GHz dBm dönüştürmesi veya tek AP saha kalibrasyonu değildir. P09 dahil, 5 GHz koşularında bu ayrım raporda yazılmalıdır.

## Öğrencilerin kullanacağı dosyalar

- [class_calibration_v2.json](../calibration/outputs/class_calibration_v2.json)
- [transfer_24_to_5ghz_v2.json](../calibration/outputs/transfer_24_to_5ghz_v2.json)
- [APPROVED_CORE_CALIBRATION_v2.json](../calibration/APPROVED_CORE_CALIBRATION_v2.json)
- Ders paketi ZIP'indeki anonim 125 kayıt, grup-fit CSV, path-loss CSV, Excel hesap tablosu ve kullanım notları.

Runner `--calibration` argümanıyla v2 dosyasını aldığında v2 onay kilidini otomatik seçer:

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json \
  --dry-run
```

**Güncel çalışma izni:** `--dry-run` gerçek simülasyon değildir. P01/P02/P04–P11/P13/P16 grupları, **kendi ortamlarında [P0/P1 öğrenci pilotu](STUDENT_PILOT_GATE.md) PASS** olduktan sonra tam core deneylerini başlatabilir; eğitmenin merkezi smoke-test kapanışını beklemek gerekmez. P03/P12/P14/P15 özel starter gerektirir.

Öğrencilerin `matrix.json` dosyalarını ve Pxx kodlama görevlerini değiştirmiyoruz. Bu güncelleme **ortak deney girdisidir**, çözüm kodu değildir. Makale/hedef yayın amacı yoktur.

### Süreklilik

v1 JSON ve belge tarihsel izlenebilirlik için silinmedi. Öğrenciler **yalnız v2** kullanmalıdır; v1 ve v2 sonuçları aynı analizde karıştırılmamalıdır.
