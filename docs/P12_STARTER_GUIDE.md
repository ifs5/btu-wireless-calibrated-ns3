# P12 — Eğitmen minimum starter ve öğrenci geliştirme akışı

> **11 Aralık 2026 — Eğitmen minimum starter doğrulaması: PASS.** Resmî ns-3.48 gerçek C++ build ve aynı-kanal P0/P1 koşuları başarılı: P0 throughput **20.457498 Mbps**, P1 throughput **20.458480 Mbps**; her ikisinde UDP teslimi var. `channelPlan=separate` isteğinin öğrenci TODO nedeniyle fail-closed reddedilmesi de doğrulandı. [Bağımsız GitHub Actions kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850). **Bu sonuç ayrı kanal mekanizması, BSSID/association kanıtı veya öğrenci çözümünün kabulü değildir.**

**Kapsam:** P12'yi alan **Grup 9 ve Grup 10**. Zorunlu deney: 4 senaryo × 5 seed/run = **20 simülasyon**. Bu dosya iki grup için aynı minimum ağ altyapısını tanımlar; öğrencilerin projelerine ait geliştirme kodunu vermez.

## 1. Eğitmenin sağladığı somut altyapı

- [`ns3/p12-two-bss-starter.cc`](../ns3/p12-two-bss-starter.cc): iki AP, **farklı SSID/BSSID** ve iki ayrı STA topluluğu (10 toplam STA, 5+5).
- 5 GHz / 20 MHz / 802.11ax; **aynı 36. kanal** üzerinde iki BSS, ortak `YansWifiChannel` nesnesi üzerinden RF kaynak paylaşımı ve gerçek contention.
- AP'ler 12 m ayrık, her AP'nin etrafında radius 8 m ile STA yerleşimi; aynı kaynakla karşılaştırılabilir sabit topoloji.
- Her AP'ye doğru UDP uplink ve sink, ayrı IPv4 alt ağı; `FlowMonitor` üzerinden **yalnız aggregate** throughput/PDR/delay/Jain CSV. BSS'lerin ayrı sonuçlarını **bilerek vermiyoruz**.
- Log-distance exponent P0=2; P1=`class_calibration_v2` medyan n=0.489060; 5 GHz 1 m Friis referans kaybı `≈46.427183 dB`. Ortak n, bantlar arası **ders varsayımıdır**.
- `--channelPlan=same` çalışır. **`--channelPlan=separate` bilerek uygulanmamıştır:** uygulaması ve fiziksel PHY/kanal doğrulaması öğrencinin işidir.

## 2. Eğitmen başlangıç pilotu (P0 ve P1, iki gerçek koşu)

Repo kökünde; `--ns3-root` yolunu **kendi ns-3.48 kurulumunuzla** değiştirin:

```bash
python3 scripts/p12_starter_pilot.py --ns3-root /path/to/ns-3.48
```

Pilot v2 kalibrasyon ve aktarım SHA-256 kilidini doğrular, starter'ı ns-3.48 `scratch/` dizinine **yalnız mevcut ve aynı içerikliyse** kopyalar, derler; `same-P0` ve `same-P1` için birer gerçek koşu çalıştırır.

Beklenen kanıtlar:
- `results/P12_starter_pilot.csv` (2 ham satır; iki ayrı model).
- `results/P12_starter_pilot.csv.manifest.json` (kalibrasyon, matris, kaynak ve sonuç SHA-256).
- Konsolda `PASS` ile iki ayrı AP MAC adresi ve pozitif UDP teslimi.

Aynı kanallı başlangıç pilotu, **ayrı kanal mekanizmasının doğrulandığı anlamına gelmez.** Scratch'teki farklı kaynak dosyası üzerine yazılmaz; eski çıktı `--overwrite` olmadan korunur.

### Hata ayıklama

- `P12 STARTER PILOT FAILED` veya derleme hatası: ns-3 sürümünü, hata mesajını ve commit SHA'yı paylaşın.
- Sadece `--dry-run` veya C++ derlemesi başarıyla sonuçlandıysa bile gerçek UDP teslimi kanıtı olmadan PASS kabul etmeyin.
- `P03/P12/P14/P15` hâlâ **common** `student_pilot.py` / `run_matrix.py` kullanmaz; bu P12'ye özel iki pilot/sürücü kullanılacak.

## 3. Öğrencinin kendi koduyla devam etmesi

Minimum kaynak dosyasını özel öğrenci reposuna **kopyalayıp değiştirin**. Public eğitmen reposuna çözüm commit'i göndermeyin. [Resmî P12 görev sözleşmesi](../projects/P12/STUDENT_TASKS.md) değişmemiştir. Öğrenciden özellikle:

1. `--channelPlan=separate` seçeneğinde **gerçekten farklı/non-overlapping Wi-Fi PHY kanal ayarları** sağlayan kod; aynı durumdaki kanal 36/36 ile separate durumunun frekans/kanal farklılığını kayıtla kanıtlama.
2. İki **gerçek BSSID ve STA association** durumunun doğrulanması.
3. İki ayrı BSS için throughput, PDR ve gecikme hesapları; agregat ile toplam tutarlılığı.
4. Mekanizma için olumlu ve sınır/olumsuz kabul testleri; grafik, ham CSV, analiz komutları, `AI_USAGE.md`.

**Yalnız `channel_plan` metnini değiştirmek veya farklı SSID yazmak kanal ayrımı değildir.** Komşu 20 MHz kanalların ayrılığı, Wi-Fi PHY'nin gerçek `ChannelSettings` değerlerinden veya geçerli trace/configuration kanıtından gösterilmeli. Sadece toplam paket kaybından gerçek collision sayısı türetmeyin.

## 4. Öğrenci P12 deneme ve tam 20 koşu sürücüsü

Öğrencinin **kendi oluşturduğu `p12-my-implementation.cc`** kaynak dosyasını vererek:

```bash
# Önce 4 senaryo × 1 tekrar (same/separate, P0/P1):
python3 scripts/run_p12_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --student-source /path/to/private/P12/p12-my-implementation.cc \
  --smoke

# Smoke PASS ve ayrıca gerçek kanal / association kabul testleri sonrasında:
python3 scripts/run_p12_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --student-source /path/to/private/P12/p12-my-implementation.cc \
  --full
```

Sürücü `projects/P12/matrix.json` **değiştirilmeden** kullanır. İlk deneme dört ayrı senaryo ve tek run, zorunlu full matris ise **20 run** üretir. `--full` yalnız önceki öğrenci smoke manifestindeki kaynak, matris, kalibrasyon hash'leri değişmemişse kabul edilir. Full öncesi özel kodun ayrı kanal mekanizması bitirilmiş olmalıdır; eğitmen minimum starter'ı tam koşuda **bilerek FAIL** verir.

Üretilen dosyalar:

- `results/P12_student_smoke.csv` ve `.manifest.json` — öğrenci pilotu.
- `results/P12_student_raw.csv` ve `.manifest.json` — 20 ham deney satırı.

Bu otomasyon **yalnız CSV kimlik/parametre, temel metrik aralığı, bütünlük ve tamamlanma** testidir. Fiziksel kanal ayrımı veya doğru association otomatik doğrulanmış sayılmaz; bunlar öğrenci kodu ve testlerinin değerlendirme konusudur.

**Önemli kaynak güvenliği:** C++ dosyası ns-3 `scratch/p12-student.cc` içine yalnız içerik eşleşiyorsa kopyalanır. Farklı dosya varsa sessizce ezilmez. Öğrenci özel kaynak değişikliği yapınca kendi `scratch` kopyasını bilinçli güncelleyip pilotu yeniden çalıştırır. Ham CSV üzerine yazma yalnız açık `--overwrite` ile mümkündür.

## 5. Başlangıç smoke-test'ten çıkarılacak ders

Mevcut 10 STA × 2 Mbps/STA yük altında P0/P1 aynı-kanal throughput değerleri hemen hemen aynıdır (**yaklaşık 20.46 Mbps**). Bunun nedeni trafik yükünün her zaman WLAN'ı doyurmamasıdır. **Öğrenci same/separate karşılaştırmasında mutlaka belirli büyüklükte ceza veya kazanım bulmak zorunda değildir.** Ek yüksek trafik yükü deneyleri yapılacaksa **core 20 koşuluk matrise dokunulmadan**, ayrı `exploratory` etiketli uzantı olarak raporlanabilir. Kaynağın beacon jitter özelliği iki AP'nin beacon yayınlarının yapay biçimde sürekli aynı ana denk gelmesini engellemek için etkinleştirilmiştir.

**Metrik birimi:** Bu temel CSV'deki `aggregate_throughput_mbps`, `FlowMonitor.rxBytes` ile **IP katmanında** hesaplanır; UDP/IP başlık byte'larını içerir. Bu nedenle uygulama katmanında 10 × 2 Mbps yük verilse de IP-katmanı throughput yaklaşık 20,46 Mbps görünebilir. Bunu uygulama katmanı *goodput* veya MAC/PHY kapasitesi olarak etiketlemeyin; per-BSS karşılaştırmada metrik tanımını tutarlı tutun.

## 6. Öğrenci teslim kabul listesi

Her iki P12 grubunun aynı ölçütlerle değerlendirilmesi için [P12 kabul kontrol listesi](P12_ACCEPTANCE_CHECKLIST.md) kullanılacaktır. Liste kaynak kodu değil, doğrulama ve teslim gereksinimlerini içerir.

## 7. Eğitmen ile öğrenci sorumluluğu

| Görev | Sorumlu |
|---|---|
| Aynı-kanalda 2 AP + iki STA grubu + UDP ve P0/P1 başlangıcı | Eğitmen |
| Minimum C++ derleme / 2 pilot koşu kontrolü | Eğitmen CI ve öğrencinin kendi ortamı |
| Same vs separate kanal konfigürasyonunun kodlanması | Öğrenci |
| BSSID/association kontrolü ve BSS bazlı sayaçlar | Öğrenci |
| Mekanizma pozitif + olumsuz kabul testleri | Öğrenci |
| 4 × 5 tam deney otomasyonu ve CSV korunması | Ortak P12 sürücüsü + öğrenci kaynak kodu |
| Grafik, yorum, sınırlılık, AI kullanım beyanı | Öğrenci |

**Bu dersteki hedef:** Öğrencilerin gerçek Wi-Fi mekanizmasını kodlayıp doğrulaması; bilimsel makale veya yeni saha ölçümü zorunluluğu yoktur.
