# Kablosuz Ağlar Dönem Projesi — 2026–2027

> **11 Aralık 2026 — GÜNCEL v2 KARARI:** Beş ayrı grubun (125 kayıt; üç yüzde→yaklaşık dBm, iki doğrudan dBm) tahminleri eşit ağırlıkla kullanıldı: **P0=2.000000, P1=0.489060 (grup medyanı), P2=0.321420 (grup Q1), P3=1.650886 (grup Q3)**. 2,4/5 GHz için aynı n varsayımı ve frekansa özel 1m Friis kaybı uygulanır. **v1 tek-grup değerleri geçersizdir**. [Ayrıntılı güncel politika](CLASSROOM_CALIBRATION_V2.md). Aşağıdaki eski 5 GHz ve dört grup koşulları tarihsel tasarımdır; güncel ders sürümü için uygulanmaz.

**Projenin ders notuna etkisi:** %30  
**Grup büyüklüğü:** 2 öğrenci  
**Hedef:** 30 öğrenci için 15 ikili grup / 16 proje konusundan 15'i; kayıt 32 olursa 16 ikili grup  
**Final sunumu:** 14. hafta; en fazla 5 slayt; 5 dakika sunum + 2 dakika soru-cevap

## Projenin temel fikri

Bu çalışma bir literatür özeti değildir. Tüm gruplar aynı araştırma akışını izler:

`ÖLÇ -> KALİBRE ET -> DOĞRULA -> SİMÜLE ET -> ANALİZ ET -> AÇIKLA`

### Uygulanmakta olan 11 Aralık 2026 kalibrasyon kararı

Beş farklı laboratuvar grubunun teslim ettiği **125 ölçüm** üzerinden `class_calibration_v2` hazırlandı; yüzdelik ölçümlere yaklaşık dBm eşlemesi uygulandı, grupların (n) değerlerinden eşit ağırlıklı medyan ve Q1/Q3 hesaplandı. **Yeni öğrenci ölçümü istenmiyor.** P0=2, P1=0.489060, P2=0.321420, P3=1.650886. Bantlar arasında ortak n kabul edilmesi ders modeli varsayımıdır; frekansa özgü 1m Friis loss kullanılır. Eski 5 GHz/dört-grup/hafta 6 planı geçersizdir. [Güncel kaynak ve kısıtlar](CLASSROOM_CALIBRATION_V2.md).

**Ortak starter grupları**, eğitmenin merkezi test onayını beklemeksizin **kendi ns-3.48 P0/P1 pilotu PASS** olunca tam core deneylere geçebilir. P03/P12/P14/P15 özel başlangıç gerektirir. [Pilot kontrolü](STUDENT_PILOT_GATE.md).

## Ortak propagation durumları

- **P0 textbook:** `n = 2.0` — zorunlu
- **P1 calibrated:** sınıf median `n` — zorunlu
- **P2 optimistic:** sınıf Q1 `n` — **P05 için zorunlu**, diğer projelerde sensitivity/bonus
- **P3 pessimistic:** sınıf Q3 `n` — **P05 için zorunlu**, diğer projelerde sensitivity/bonus

**Önemli:** Fit edilen RSSI intercept değeri ns-3 `ReferenceLoss` olarak doğrudan kullanılmaz. Core workflow, frekans ile uyumlu 1 m Friis loss değerini reference loss olarak kullanır; ölçümden `n` aktarılır.

## Tüm projeler için zorunlu bilimsel gereksinimler

Her proje aşağıdakileri içermelidir:

1. Açık bir research question ve test edilebilir hypothesis.
2. Birincil independent variable ve açıkça tanımlanmış controlled variables.
3. P0 vs P1 propagation karşılaştırması.
4. Dondurulmuş (frozen) scenario matrix ve dersin seed/run politikası.
5. Ham (raw) CSV sonuçları.
6. Tekrar koşularından mean, standard deviation ve %95 confidence interval.
7. Bir primary KPI ve proje ile ilişkili ortak metric'ler.
8. Kanıta dayalı interpretation ve limitations.
9. Reproducible repo yapısı.
10. `AI_USAGE.md` açıklama/doğrulama kaydı.

## Zorluk ve adalet

Zorluk **otomatik puanla değil, core scope ile** dengelenir. Standard projelerin deney matrisi daha geniştir. Advanced projelerin core matrisi daha küçüktür ve daha güçlü starter desteği vardır.

Zor bir projeyi seçmek otomatik bonus sağlamaz. Core çalışma eksiksiz ve reproducible hale geldikten sonra yapılan gerçek bir **Advanced Extension** için **+0…5 proje puanı** verilebilir. Bonus, proje bileşeninin ders başarı notuna katkısını **30 puanın üzerine çıkarmaz**. Final proje notu = min(100, core puanı + kazanılan bonus); ders katkısı = final proje notu × 0.30.

## Notlandırma

Proje 100 puan üzerinden değerlendirilir ve ders notuna %30 ağırlıkla yansıtılır.

| Bileşen | Puan |
|---|---:|
| Proposal ve araştırma sorusunun netliği | 5 |
| Ölçüm kaynağı, kalibrasyon ve P0/P1 baseline | 10 |
| Deney tasarımı, değişkenler ve frozen matrix | 15 |
| Teknik ns-3 uygulaması | 20 |
| Sonuçlar, istatistik ve kanıta dayalı yorum | 20 |
| Repo, ham veri, yeniden üretilebilirlik ve AI kaydı | 10 |
| Final rapor | 10 |
| Sunum ve bireysel soru-cevap | 10 |
| **TOPLAM** | **100** |

## Öğrenci geliştirme akışı

Instructor starter repository public'tir. Öğrenci geliştirme repoları grading süresince private tutulmalıdır. Değerlendirme sonrasında reproducible ve uygun çalışmalar, izin/kredi süreci gözetilerek research repository'ye aktarılabilir.

Ayrıntılı repo kullanımı: [`REPO_KULLANIMI.md`](REPO_KULLANIMI.md)

## Öğrenci belgeleri ve ilgili dosyalar

- [`PROPOSAL_TEMPLATE.md`](PROPOSAL_TEMPLATE.md)
- [`AI_POLICY.md`](AI_POLICY.md)
- [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)
- [`PROJECT_SCHEDULE.md`](PROJECT_SCHEDULE.md)
- [`PROJECT_CATALOG.md`](PROJECT_CATALOG.md)
- `projects/project_catalog.csv`
- `projects/Pxx/README.md`

## Starter teslim koşulu

`calibration/outputs/calibrated-channel.json` yalnız demo dosyasıdır; **gerçek deneylerde `class_calibration_v2.json` kullanılmalıdır.** Öğrenci, kendi ns-3.48 ortamında P0/P1 pilotu PASS olduğunda merkezî eğitmen onayını beklemeksizin tam core koşulara başlayabilir. P03/P12/P14/P15 özel starter gerektirir ve ortak runner ile çalıştırılamaz.

## 16 konunun açıklaması

Her projenin araştırma sorusu, değişkenleri, core deneyleri ve sınırları [proje kataloğunda](PROJECT_CATALOG.md) ve `projects/Pxx/README.md` altında bulunur. Öğrencilere ayrıca *Kablosuz_Aglar_Donem_Projesi_Sartnamesi_Aciklamali_v2.docx* ve *Kablosuz_Aglar_Proje_Matrisi_Aciklamali_v2.xlsx* dağıtılır.
