# P14 — EDCA / QoS minimum starter ve öğrenci uygulama yönergesi

> **11 Aralık 2026 — EĞİTMEN MİNİMUM STARTER: REAL ns-3.48 PASS.** GitHub Actions'da C++ derleme, iki gerçek `lightBE` P0/P1 UDP koşusu ve öğrenciye bırakılan `heavyBE` modunun fail-closed reddi doğrulandı. P0 **20.455533 Mbps / %99.961594 PDR**; P1 **20.456515 Mbps / %99.966395 PDR** (FlowMonitor **IP-katmanı** throughput). [Bağımsız gerçek ns-3.48 test kaydı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687). Bu **gerçek ToS→AC eşlemesi veya voice önceliği kanıtı değildir**.

**Atama:** Grup 7 (iki öğrenci). **Resmî deney:** 4 senaryo × 5 tekrar = **20 koşu**; mevcut `projects/P14/matrix.json` korunmuştur.

> **Önemli pedagojik sınır:** Bu starter, Wi-Fi 6 QoS-capable MAC ile iki **mantıksal** trafik ailesinin (voice/delay-sensitive ve best-effort) UDP paketlerini çalıştırır. **Voice henüz EDCA'da öncelikli değildir:** starter tüm akışları varsayılan ToS ile gönderir, `AC_VO` ataması veya doğru MAC kuyruğundan geçtiğine dair kanıt vermez. Bunu öğrenciler uygulayacaktır. Eğitmen minimumunun PASS olması, EDCA etkinliği kanıtı değildir.

## 1. Eğitmenin hazır sağladığı bileşenler

- [`ns3/p14-qos-starter.cc`](../ns3/p14-qos-starter.cc): 5 GHz/20 MHz/802.11ax, 1 QoS destekli AP + **10 QoS destekli STA**, sabit halka yerleşimi; ns-3.48 Wi-Fi/FlowMonitor.
- **5 voice-intent STA** → AP UDP port **6000**, **5 best-effort STA** → AP UDP port **6001**. Bunlar **henüz gerçek EDCA AC kategorileri değil**, mantıksal/uygulama sınıf etiketleridir.
- `trafficMix=lightBE` için toplam UDP kaynakları, P0 (`n=2`) ve sınıf v2 P1 (`n=0.489060`) yayılım modeli, 1 m 5 GHz Friis referansı `≈46.427183 dB`.
- Toplam throughput, PDR, delay ve Jain fairness için başlangıç CSV'si; `qos_supported`, `logical_voice_stas`, `logical_be_stas` alanları.
- `trafficMix=heavyBE` **bilerek hata verir**: BE yükünün artırılması öğrencinin programlama görevi. Eğitmen, sınıf başına sonuçları veya MAC ToS→AC eşlemesini hazır vermiyor.

## 2. Minimum iki koşuluk P0/P1 testi

Güncel public repo kökünde, sisteminizdeki ns-3.48 yolunu belirterek:

```bash
python3 scripts/p14_starter_pilot.py --ns3-root /path/to/ns-3.48
```

Araç onaylı `class_calibration_v2` ve teorik 5 GHz aktarım **SHA-256** kilitlerini kontrol eder; farklı `scratch/p14-qos-starter.cc` kaynağının üzerine yazmaz, minik C++ programını derler ve **lightBE-P0 / lightBE-P1** senaryolarını birer kez çalıştırır. Ham veriler:

- `results/P14_starter_pilot.csv`;
- `results/P14_starter_pilot.csv.manifest.json`.

Pilot **PASS**, QoS-capable AP/STA'ların bulunduğunu ve UDP'nin iletilebildiğini gösterir. **AC seçimi, voice ayrıcalığı ve heavy load çalışması bu pilotun kapsamı değildir.**

### P0/P1 fiziksel parametreleri

| Parametre | Değer |
|---|---:|
| Frekans/kanal | 5 GHz, 20 MHz, kanal 36 |
| STA sayısı | 10 (5+5 mantıksal trafik ailesi) |
| AP–STA yarıçapı | 8 m |
| Başlangıç offered load | Her STA için 2 Mbps; voice ve BE eşit |
| P0 | n = 2 |
| P1 | n = 0.489060 |
| Friis(1 m, 5 GHz) | 46.427183 dB |

Bu P1, **beş laboratuvar grubunun karma bant ve yüzde→yaklaşık dBm verilerinden elde edilen ortak medyandan** elde edilen **ders parametresidir**. 5 GHz saha ölçümü veya anten performans doğrulaması olarak sunulmaz. Model ve sınırlılıklar: [kalibrasyon v2](CLASSROOM_CALIBRATION_V2.md).

## 3. Öğrencilerin yazması gereken gerçek programlama

Grup 7, minimum C++ dosyasını **kendi özel reposuna kopyalayıp genişletir**. Üç temel iş:

1. **Gerçek QoS eşlemesi:** iki trafik türünün seçilen IPv4 ToS/user priority değerlerini AP/STA 802.11e/WMM **Access Category** ile ilişkilendirir. Yalnız port veya etiketi değiştirmek **AC_VO kullandığının kanıtı değildir**. İlgili queue/frame trace ya da güvenilir MAC-queue kontrolünü raporlar.
2. **`heavyBE` uygulaması:** Voice offered load (2 Mbps/STA) *sabit* kalır; **yalnız BE offered load artırılır**. Heavy seviye öğrencilerce açıkça belirlenir, aynı P0/P1 için aynı tutulur ve CSV'ye yazılır.
3. **Sınıf bazlı metrikler:** voice/BE için ayrı throughput, delay, PDR, tx/rx packets raporlanır; toplamlarla tutarlılık test edilir. `FlowMonitor.rxBytes` IP başlıklarını içerdiği için bu metrik IP-layer throughput'tur, salt UDP uygulama payload goodput'u değildir. Application goodput ayrıca ölçülürse ayrı etiketlenir.

Öğrencinin P14 `STUDENT_TASKS.md` gereği en az bir pozitif, bir olumsuz/sınır testi vardır. Voice'un her koşulda BE'den üstün olması **kabul şartı değildir**.

## 4. Öğrenci dört-senaryo pilotu ve 20-koşu sürücüsü

Öğrencilerin kendi kodundan oluşturduğu `p14-my-implementation.cc` yolunu kullanın:

```bash
# Önce lightBE/heavyBE × P0/P1, her biri 1 run:
python3 scripts/run_p14_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --student-source /path/to/private/P14/p14-my-implementation.cc \
  --smoke

# Dört senaryolu pilot PASS ve gerçek AC trace/test kanıtından sonra:
python3 scripts/run_p14_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --student-source /path/to/private/P14/p14-my-implementation.cc \
  --full
```

Bu betik öğrencinin kendi kaynak kodunu `scratch/p14-student.cc` içine **yalnız aynı içerik varsa** kopyalar, farklı mevcut dosyanın üzerine yazmaz. Deney matrisini değiştirmez; önceden var olan sonuçlar `--overwrite` açık verilmeden korunur. Öğrencinin C++ SHA değişirse `--full` öncesi `--smoke` yeniden gerekir.

- Pilot: `results/P14_student_smoke.csv` ve `.manifest.json` (4 koşu).
- Tam deney: `results/P14_student_raw.csv` ve `.manifest.json` (20 koşu).

Öğrenci sürücüsü **ek sütunlar** bekler; minimum eğitmen C++ kaynağı bunları üretmez:

```text
voice_throughput_mbps, be_throughput_mbps,
voice_pdr_pct, be_pdr_pct,
voice_mean_delay_ms, be_mean_delay_ms,
voice_load_mbps_per_sta, be_load_mbps_per_sta,
voice_tx_packets, be_tx_packets,
voice_rx_packets, be_rx_packets
```

Bu alanlar, BE yükünün heavy durumunda arttığını, voice yükünün sabit kaldığını ve sınıf metriklerinin toplamla tutarlı olduğunu doğrulamak içindir. **CSV ile veri tutarlılığı, gerçek EDCA kuyruğunu kanıtlamaz.** MAC queue/AC eşlemesi öğrenci kabul testleriyle ayrıca doğrulanmalıdır.

**Kaynak değişimi:** `scratch/p14-student.cc` öğrenci dosyanızdan farklıysa script bunun üzerine yazmaz. Bilinçli olarak yerel scratch kopyasını güncelleyip iki baştan pilotu yeniden çalıştırın. Önceki ham CSV'yi özel depoda koruyun.

## 5. Ortak öğrenci kabul ölçütleri

[**P14 kabul kontrol listesi**](P14_ACCEPTANCE_CHECKLIST.md), Grup 7'nin proje kodunu, trafik yükünü, EDCA mekanizmasını ve analizini değerlendirmek için hazırlanmıştır.

## 6. Çalışma izinleri ve sınırlılıklar

- Ortak `scripts/student_pilot.py` ve `scripts/run_matrix.py` **P14'te kullanılmaz**. Bu projede özel P14 araçları geçerlidir.
- Eğitmenin minimum baseline smoke-test'i başarılıysa öğrenciler ToS/AC, heavyBE ve per-class işlevlerine **beklemeden** başlayabilir.
- Öğrencilerin gerçek `--smoke` PASS ve mekanizma kabul testleri tamamlanmadan tam 20 koşuya geçmeleri uygun değildir.
- Bilimsel makale hedefi ve yeni saha ölçümü zorunluluğu yoktur; temel ölçüt programlama, doğrulama ve sonuç yorumudur.
