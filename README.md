# BTÜ Ölçüm-Kalibrasyonlu Kablosuz Ağlar / ns-3 (2026–2027)

> **11 Aralık 2026 — GÜNCEL v2 KARARI:** Beş ayrı grubun (125 kayıt; üç yüzde→yaklaşık dBm, iki doğrudan dBm) tahminleri eşit ağırlıkla kullanıldı: **P0=2.000000, P1=0.489060 (grup medyanı), P2=0.321420 (grup Q1), P3=1.650886 (grup Q3)**. 2,4/5 GHz için aynı n varsayımı ve frekansa özel 1m Friis kaybı uygulanır. **v1 tek-grup değerleri geçersizdir**. [Ayrıntılı güncel politika](docs/CLASSROOM_CALIBRATION_V2.md). Aşağıdaki eski 5 GHz ve dört grup koşulları tarihsel tasarımdır; güncel ders sürümü için uygulanmaz.

Bu depo, **Kablosuz Ağlar** dersi dönem projesi için ortak araştırma ve simülasyon altyapısıdır.

Temel yaklaşımımız:

`ÖLÇ -> KALİBRE ET -> DOĞRULA -> SİMÜLE ET -> ANALİZ ET -> AÇIKLA`

Tüm gruplar aynı ölçüm-temelli propagation baseline'ını, aynı seed/run politikasını ve ortak sonuç şemasını kullanır; fakat farklı network-level araştırma sorularını inceler. Böylece projeler ayrı olsa da dönem sonunda sonuçlar birleştirilebilir ve seçilen senaryolar yayın kalitesinde tekrar çalıştırılabilir.

## Önemli sınıf bilgisi ve kalibrasyon kararı (2026–2027)

- 30 öğrenci varsa **15 ikili proje grubu**; kesin kayıt 32 olursa **16 ikili proje grubu** oluşur. **16 farklı proje konusu** bir havuzdur; 30 öğrencilik sınıfta bir konu atanmamış kalabilir.
- Daha önceki **6 adet 5 kişilik laboratuvar grubu (L01–L06)** bağımsız ölçüm birimleridir; çiftlere ayrıldıklarında 15 ya da 16 bağımsız ölçüm sayılmazlar.
- Kalibrasyonun ilk kaynağı **3. hafta LOS RSSI(dBm)-mesafe ham ölçümleridir**. İlk hafta Wi-Fi keşif lab'ı n hesabında kullanılmaz.
- Aynı AP/BSSID, bant, LOS rota ve yeterli tekrar koşullarına sahip **en az 4 eski lab grubu** geçerliyse bu verilerden tek bir sınıf kalibrasyonu hesaplanır. Aksi durumda eski L01–L06 ekipleri 5. hafta aynı 5 GHz AP, rota, cihaz ve ölçüm yöntemiyle 1/2/4/8/12 m noktalarında üçer tekrar alır; yeni kampanya tek başına kalibrasyon kaynağı olur.
- Her geçerli eski laboratuvar grubu için bir `n` tahmini yapılır. **P1 = bu n değerlerinin medyanı**, **P2 = Q1 (%25 çeyrek)**, **P3 = Q3 (%75 çeyrek)**. Çeyrek hesabında `QUARTILE.INC` yöntemi kullanılır. P0'ın n değeri sabit 2'dir.
- **P05'te P0/P1/P2/P3 zorunlu core'dur; diğer projelerde P0/P1 core, P2/P3 çoğunlukla optional/sensitivity'dir.**
- `calibration/outputs/calibrated-channel.json` içindeki mevcut sayılar **SENTETİK ÖRNEKTİR**, 2026 sınıfının ölçümleri değildir; bunun yerine güncel `calibration/outputs/class_calibration_v2.json` ders sürümünü kullanın. Eğitmen **6. haftada class_calibration_v1** (tarihsel eski plan) (eski tasarım; güncel ders kararı yukarıda) kaynağını/sürümünü yayımlamadan ve ns-3.48 starter compile/smoke-test onayı vermeden gerçek core campaign başlamamalıdır.
- Yeni açıklamalı öğrenci Word belgeleri ve Excel matrisi v2.0, konu/kalibrasyon/notlandırma açısından öncelikli kaynaktır.

## Hedef ortam

- **ns-3.48**
- Ortak ders ortamı için Linux/Ubuntu önerilir
- Orkestrasyon ve analiz için Python 3.10+
- Teknik değişken/alan adları (`project_id`, `n_sta`, `model_label` vb.) veri birleştirme ve yayın reproducibility'si için İngilizce tutulur; açıklamalar Türkçedir.

Resmî ns-3 dokümantasyonu: https://www.nsnam.org/docs/

## Hızlı başlangıç

### 1. ns-3.48'i kurun ve doğrulayın

Kurulum adımları için [`environment/SETUP.md`](environment/SETUP.md) dosyasını izleyin.

### 2. Week 2–3 ölçümlerinizi ortak şemaya aktarın

Şablon:

`calibration/raw/measurement_template.csv`

Sınıf ölçümlerinden calibration üretmek için:

```bash
python3 scripts/estimate_calibration.py calibration/raw/class_measurements.csv \
  --output-json calibration/outputs/calibrated-channel.json \
  --summary-csv calibration/outputs/calibration-units.csv
```

Bu adım her ölçüm birimi/grup için log-distance exponent `n` hesaplar; sınıf ortak kalibrasyonu için grup bazlı `n` değerlerinin median/Q1/Q3 özetini üretir.

### 3. Size atanan projeyi açın

Örneğin P01:

```text
projects/P01/
├── README.md
└── matrix.json
```

16 projenin özeti için [`docs/PROJECT_CATALOG.md`](docs/PROJECT_CATALOG.md) dosyasına bakın.

### 4. Önce dry-run yapın

```bash
python3 scripts/run_matrix.py \
  --ns3-root /path/to/ns-3.48 \
  --matrix projects/P01/matrix.json \
  --dry-run
```

Komutlar beklediğiniz gibi olsa bile **henüz doğrudan gerçek deney başlatmayın**. Gerçek koşu için eğitmenin onayladığı `class_calibration_v1.json` ve SHA-256 kilidi gerekir; sentetik demo dosyası reddedilir. Ayrıntı: [`docs/RUNNER_KULLANIMI.md`](docs/RUNNER_KULLANIMI.md).

### 5. Sonuçları doğrulayın ve özetleyin

```bash
python3 scripts/validate_results.py results/P01_raw.csv
python3 scripts/aggregate_results.py results/P01_raw.csv --output results/P01_summary.csv
```

## Ortak propagation durumları

- **P0 — Textbook:** `n = 2.0`
- **P1 — Calibrated:** sınıf median `n`
- **P2 — Optimistic:** sınıf Q1 `n` (çoğunlukla sensitivity/bonus)
- **P3 — Pessimistic:** sınıf Q3 `n` (çoğunlukla sensitivity/bonus)

Önemli modelleme kuralı: Week 3'te fit edilen RSSI intercept `A`, ns-3 `ReferenceLoss` ile aynı şey değildir. Core workflow'da `ReferenceLoss`, ilgili frekans için 1 m Friis loss olarak hesaplanır; ölçümden doğrudan aktardığımız temel parametre `n` değeridir.

## Projede öğrencinin geliştireceği kod

Eğitmen, **projelerin hazır çözümünü** değil, doğru çalıştığı doğrulanmış minimum başlangıç ağını ve deney matrisini sağlar. Her proje grubunun kendi C++/Python katkısı, otomatik testi, grafiği ve yorumu olacaktır. Sadece matris çalıştırmak yeterli değildir.

**[16 projenin ayrı öğrenci görevleri ve kabul ölçütleri](docs/STUDENT_WORK_CONTRACTS.md)** · **[Eğitmenin minimum starter / doğrulama kapıları](docs/INSTRUCTOR_FEASIBILITY_GATES.md)**

P03/P12/P14/P15'te özel starter ve common ns-3.48 çalışma doğrulaması **henüz tamamlanmadı**; bu aşamada öğrenci çözümleri repoya eklenmedi.

## Starter kapsamı

Ortak `ns3/btu-calibrated-wifi.cc` motoru şu projelerin temel starter'ıdır:

**P01, P02, P04–P11, P13 ve P16.**

P03, P12, P14 ve P15; hidden terminal, iki BSS interference, EDCA ve OFDMA gibi mekanizmalar nedeniyle özel starter gerektirir. Bu projelerde resmî ns-3.48 örnekleri temel alınır. Ayrıntılar: [`docs/ADVANCED_STARTERS.md`](docs/ADVANCED_STARTERS.md).

## Repo nasıl kullanılacak?

Bu **public instructor repository** şunları içerir:

- ortak starter code,
- kalibrasyon araçları,
- proje matrisleri,
- ortak sonuç şeması,
- reproducibility kuralları,
- AI/LLM kullanım politikası,
- dönem sonunda anonimleştirilmiş/agregat research artifacts.

Öğrenci grupları geliştirmelerini **grading tamamlanana kadar private repository** üzerinde yapmalıdır. Public repodan starter sürümü alınır; öğrenci repo'sunda kendi kodu, `AI_USAGE.md`, raw results ve analysis dosyaları tutulur. Ayrıntılı akış: [`docs/REPO_KULLANIMI.md`](docs/REPO_KULLANIMI.md).

## Çalıştırma güvenliği

Runner artık dry-run sırasında **hiçbir sonuç dosyasını silmez**. Gerçek koşuda `--calibration` ile eğitmenin onayladığı dosya açıkça verilmelidir; mevcut CSV üzerine izinsiz yazılmaz ve tamamlama SHA-256 manifest'i oluşturulur. **12 taklit ns-3 testi geçti; gerçek ns-3.48 derleme/smoke-test henüz yapılmadı.** [Güvenli runner kılavuzu](docs/RUNNER_KULLANIMI.md).

## Öğrenci belgeleri

- Proje şartnamesi: [`docs/PROJECT_SPEC.md`](docs/PROJECT_SPEC.md)
- Proje Tercih ve Hazırlık Formu (v3.0): [`docs/PROPOSAL_TEMPLATE.md`](docs/PROPOSAL_TEMPLATE.md)
- AI/LLM politikası: [`docs/AI_POLICY.md`](docs/AI_POLICY.md)
- Repo kullanım kılavuzu: [`docs/REPO_KULLANIMI.md`](docs/REPO_KULLANIMI.md)

## AI / LLM kullanımı

AI araçları yasak değildir. İlke:

> **AI kullanımına izin verilir; önemli kullanım açıklanmalı, doğrulanmalı ve öğrenci tarafından anlaşılmalıdır.**

Her öğrenci reposunda `AI_USAGE.md` bulunmalıdır. Ayrıntılar: [`docs/AI_POLICY.md`](docs/AI_POLICY.md).

## Reproducibility

Aynı `matrix.json`, calibration dosyası, seed/run politikası ve commit ile sonuçların tekrar üretilebilir olması beklenir. Kurallar: [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## Lisans

ns-3 ile bağlantılı starter C++ kodu `GPL-2.0-only` uyumluluğu gözetilerek hazırlanmıştır. Depoda GNU GPL v2 lisans metni `LICENSE` altında yer alır.

## Eğitmen için release notu

Öğrencilere dağıtmadan önce common starter ve özel starter'lar aynı ns-3.48 ortamında compile/smoke-test edilmelidir. Kontrol listesi: [`docs/INSTRUCTOR_RELEASE_CHECKLIST.md`](docs/INSTRUCTOR_RELEASE_CHECKLIST.md).
