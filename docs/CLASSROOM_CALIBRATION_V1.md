# Ortak Ders Kalibrasyonu — 11 Aralık 2026 (v1)

> **ARŞİVLENMİŞ SÜRÜM:** Bu v1 dosyası artık kullanılmaz. Kullanıcının teyidiyle beş dosyanın beş ayrı grubu temsil ettiği belirlendi. Güncel P1/P2/P3 ve kaynaklar için [CLASSROOM_CALIBRATION_V2.md](CLASSROOM_CALIBRATION_V2.md) kullanın.

**Kapsam:** Yalnız 2026–2027 Kablosuz Ağlar dönem projelerinin öğretim amaçlı P0/P1/P2/P3 simülasyonları. **Bilimsel makale, saha doğrulaması veya 5 GHz ölçüm kalibrasyonu iddiası yoktur.** Önceki dört-bağımsız-grup/5 GHz şartı bu ders sürümü için **yerini bu özel onaylı profile bırakmıştır**; diğer (gerçek ölçüme dayalı) kalibrasyonların güvenlik kuralları korunur.

## Öğrencilerin kullanacağı değerler

| Durum | n | Kaynak / anlam |
|---|---:|---|
| P0 | 2.000000 | Teorik textbook değeri |
| P1 | 2.318706 | Tek 2,4 GHz gerçek dBm kaydının 1–8 m LOS fit'i |
| P2 | 2.181795 | Aynı tek kaynaktan leave-one-distance-out alt duyarlılık |
| P3 | 2.632628 | Aynı tek kaynaktan leave-one-distance-out üst duyarlılık |

**P1 JSON anahtarı `n_median`, öğrencinin mevcut ns-3 matrisini değiştirmemek için korunmuştur. Gerçek sınıf medyanı değildir. P2/P3 de altı laboratuvar grubunun Q1/Q3 değerleri değildir.**

Ana fit 1/2/4/8 metrede 20 dBm gözlemine dayalıdır. 12 m verisinde kanal 1→11 olarak kayıtlı değişim bulunduğundan eğitim amaçlı ana fit dışında bırakılmıştır. 12 m dahil 25 veriden n=1.978643 çıkar; bu sonuç kaynak kalite duyarlılığı olarak arşivlenmiştir. Saha kaynağı kampüsün seçilen G Blok AP'si değil, kişisel 2,4 GHz hotspot'tur.

## Yüzdelerin dBm karşılığı

Ham yüzde verileri **orijinal birimleri saklanarak** şu **yaklaşık** göstergeden dönüştürüldü:

`RSSI_proxy_dBm = -100 + SignalQualityPercent/2`

Microsoft'un `WLAN_SIGNAL_QUALITY` ölçeği bunu açıklamaktadır. Kaynağı bilinmeyen yüzde uygulamalarının tam aynı ölçeği kullandığı kanıtlanmamıştır. Bir yüzde grubunda bant kaydı eksik, diğerinde BSSID neredeyse her satırda farklı; ayrı Windows/5 GHz grubu da başka banda ait. Bu üç grubun tamamı normalize edilmiş tabloda bulunur, ancak doğrudan P1 regresyonuna **karıştırılmamıştır**.

## 5 GHz teorik aktarım

`PL(d,f)=PL(1m,f)+10*n*log10(d/1m)`, 1 m Friis kayıpları:

- 2,4 GHz: **40.052008 dB**
- 5 GHz: **46.427183 dB**
- Aradaki teorik fark: **6.375175 dB**

5 GHz koşulları için `n_5 := n_2.4` **bilinçli model varsayımıdır**; 5 GHz'den ölçülmüş n gibi yazılmayacak. P09'un gerçek 2,4 GHz ile aktarım 5 GHz durumları da böyle yorumlanır.

## Dosyaların konumu

- `calibration/outputs/class_calibration_v1.json`: onaylı ders senaryo değerleri.
- `calibration/outputs/transfer_24_to_5ghz_v1.json`: fiziksel varsayım ve band loss.
- `calibration/APPROVED_CORE_CALIBRATION.json`: iki JSON'un sabit SHA-256 bütünlük kilidi.

Öğretim elemanından gelen ZIP paketinde ayrıca anonim `normalized_measurements_deidentified.csv`, `source_fit_summary.csv`, `jackknife_sensitivity.csv`, `path_loss_table_24_and_5ghz.csv`, hesaplamalı Excel ve kullanım yönergesi bulunur. GitHub'a öğrenci kişisel verileri veya özgün BSSID/MAC bilgileri eklenmez.

## Çalıştırma

Mevcut `matrix.json` dosyaları **değiştirilmez**. Desteklenen common projelerde örneğin:

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v1.json \
  --dry-run
```

`--dry-run` yalnız planı gösterir. Onaylı runner gerçek koşuda hem kalibrasyonun hem 5 GHz aktarım belgesinin SHA-256'sını ve frekansa özgü Friis kaybını doğrular. **Gerçek ns-3.48 derleme/smoke-test onayı ayrıca gereklidir.** P03/P12/P14/P15 özel başlangıç kodu olmadan ortak runner ile çalıştırılamaz.

Her grubun devam eden asıl görevi kendi `STUDENT_TASKS.md` kodlama işini ve analizini yapmaktır; ortak n değerleri bunun yerine geçmez.

Kaynak bağlantıları: https://learn.microsoft.com/en-us/windows/win32/api/wlanapi/ns-wlanapi-wlan_association_attributes ve https://www2.nsnam.org/docs/models/html/propagation.html
