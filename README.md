# BTÜ Ölçüm-Kalibrasyonlu Kablosuz Ağlar / ns-3 (2026–2027)

> **11 Aralık 2026 — GÜNCEL v2 KARARI:** Beş ayrı grubun (125 kayıt; üç yüzde→yaklaşık dBm, iki doğrudan dBm) tahminleri eşit ağırlıkla kullanıldı: **P0=2.000000, P1=0.489060 (grup medyanı), P2=0.321420 (grup Q1), P3=1.650886 (grup Q3)**. 2,4/5 GHz için aynı n varsayımı ve frekansa özel 1m Friis kaybı uygulanır. **v1 tek-grup değerleri geçersizdir**. [Ayrıntılı güncel politika](docs/CLASSROOM_CALIBRATION_V2.md). Aşağıdaki eski 5 GHz ve dört grup koşulları tarihsel tasarımdır; güncel ders sürümü için uygulanmaz.

Bu depo, **Kablosuz Ağlar** dersi dönem projesi için ortak araştırma ve simülasyon altyapısıdır.

Temel yaklaşımımız:

`ÖLÇ -> KALİBRE ET -> DOĞRULA -> SİMÜLE ET -> ANALİZ ET -> AÇIKLA`

Tüm gruplar aynı ölçüm-temelli propagation baseline'ını, aynı seed/run politikasını ve ortak sonuç şemasını kullanır; fakat farklı network-level araştırma sorularını inceler. Böylece projeler farklı olsa da aynı öğretim altyapısında karşılaştırılabilir; **bilimsel makale hedefi yoktur**.

## Güncel sınıf kalibrasyonu ve öğrenci izni

- **Güncel dosya:** `calibration/outputs/class_calibration_v2.json`; P0=2.000000, P1=0.489060, P2=0.321420, P3=1.650886.
- **Kaynak:** Beş öğrenci grubunun 125 kaydı. Üç yüzde grubu için yaklaşık dBm dönüşümü uygulanmıştır; karma bantta aynı n varsayılmıştır. Bu model yalnız ders simülasyonları içindir. [v2 açıklaması](docs/CLASSROOM_CALIBRATION_V2.md).
- **Yeni ölçüm gerekmiyor.** Eski v1 ve sentetik demo kalibrasyon dosyaları kullanılmaz. P05 P0/P1/P2/P3; diğer common projeler P0/P1 zorunludur.
- **Öğrenci beklemez:** P01/P02/P04–P11/P13/P16 grupları **kendi ns-3.48 ortamlarında P0/P1 pilotu PASS** olduğunda tam matrisi çalıştırabilir. Merkezî eğitmen onayının kapanması bu izin için beklenmez. [Pilot adımları](docs/STUDENT_PILOT_GATE.md).
- **İstisna:** P03/P12/P14/P15 özel Wi-Fi mekanizması iskeletleri gerektirir.

## Hedef ortam

- **ns-3.48**
- Ortak ders ortamı için Linux/Ubuntu önerilir
- Orkestrasyon ve analiz için Python 3.10+
- Teknik değişken/alan adları (`project_id`, `n_sta`, `model_label` vb.) veri birleştirme ve tekrarlanabilirlik için İngilizce tutulur; açıklamalar Türkçedir.

Resmî ns-3 dokümantasyonu: https://www.nsnam.org/docs/

## Hızlı başlangıç

### 1. ns-3.48'i kurun ve doğrulayın

Kurulum adımları için [`environment/SETUP.md`](environment/SETUP.md) dosyasını izleyin.

### 2. Güncel v2 ortak dosyayı kullanın

Yeni ölçüm istemiyoruz. Beş grubun birleşik ders kalibrasyonu **hazırdır**: [class_calibration_v2.json](calibration/outputs/class_calibration_v2.json). Kendi dBm veya yüzde verinizden yeni P1 üretmeyin.

### 3. Size atanan projeyi açın

Örneğin P01:

```text
projects/P01/
├── README.md
└── matrix.json
```

16 projenin özeti için [`docs/PROJECT_CATALOG.md`](docs/PROJECT_CATALOG.md) dosyasına bakın.

### 4. Dry-run → P0/P1 pilot → 50/80 koşu

```bash
# P06 örneği: önce komutları listeleyin
python3 scripts/run_matrix.py --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json --dry-run

# İki gerçek P0/P1 koşusu; PASS olduğunda tam matrise geçilebilir
python3 scripts/student_pilot.py --project P06 --ns3-root /path/to/ns-3.48

# Pilot PASS sonrasında orijinal 50 koşu
python3 scripts/run_matrix.py --ns3-root /path/to/ns-3.48 \
  --matrix projects/P06/matrix.json \
  --calibration calibration/outputs/class_calibration_v2.json
```

**Merkezî eğitmen onayı beklenmez**; öğrencinin kendi pilotu PASS olmalıdır. Komutların diğer common projelere uyarlanması ve özel starter istisnaları için [öğrenci pilot yönergesi](docs/STUDENT_PILOT_GATE.md).

### 5. Sonuçları doğrulayın ve özetleyin

```bash
python3 scripts/validate_results.py results/P06_raw.csv
python3 scripts/aggregate_results.py results/P06_raw.csv --output results/P06_summary.csv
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

**P12 için iki-BSS aynı-kanal minimum C++ başlangıcı yayımlandı**, ancak `separate` kanal modu ve BSS bazlı analiz öğrenci görevidir. [P12 yönergesi](docs/P12_STARTER_GUIDE.md). P14 minimum QoS/UDP lightBE kaynak ve pilot altyapısı [yayımlandı](docs/P14_STARTER_GUIDE.md), gerçek ns-3.48 P0/P1 smoke [PASS](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687); gerçek ToS→AC ve heavyBE öğrenci görevidir. P03/P15 özel starter'ları henüz tamamlanmadı. P12 minimum kaynağın gerçek ns-3.48 build ve aynı-kanal P0/P1 smoke testleri [PASS](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850); öğrenci `separate` mekanizması ve per-BSS sonuçları ayrıca test edilir.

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
- ders sonunda anonimleştirilmiş/agregat eğitim çıktıları.

Öğrenci grupları geliştirmelerini **grading tamamlanana kadar private repository** üzerinde yapmalıdır. Public repodan starter sürümü alınır; öğrenci repo'sunda kendi kodu, `AI_USAGE.md`, raw results ve analysis dosyaları tutulur. Ayrıntılı akış: [`docs/REPO_KULLANIMI.md`](docs/REPO_KULLANIMI.md).

## Çalıştırma güvenliği

Runner artık dry-run sırasında **hiçbir sonuç dosyasını silmez**. Gerçek koşuda `--calibration` ile eğitmenin onayladığı dosya açıkça verilmelidir; mevcut CSV üzerine izinsiz yazılmaz ve tamamlama SHA-256 manifest'i oluşturulur. Önceki temel güvenlik testleri raporlandı; **63 Python testi GitHub Actions üzerinde PASS; eğitmenin gerçek ns-3.48 merkezi smoke-test'i hâlâ açık**. Bu, yerel pilotu PASS olan common öğrenci gruplarının ilerlemesine engel değildir. [Güvenli runner kılavuzu](docs/RUNNER_KULLANIMI.md) · [63 testin başarılı CI kaydı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48858290777).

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

## Eğitmen için merkezi kalite kontrolü

Eğitmen P01 gerçek smoke-test'ini ve özel starter kontrollerini ayrıca yapmalıdır. Bu merkezî kontroller tamamlanmasa bile common projelerde **öğrencinin kendi pilot PASS'i** tam koşuya geçiş için yeterlidir. Kontrol listesi: [`docs/INSTRUCTOR_RELEASE_CHECKLIST.md`](docs/INSTRUCTOR_RELEASE_CHECKLIST.md).
