# Eğitmen fizibilite kapıları — öğrenci bekleme politikasından ayrı

**11 Aralık 2026 kararı:** Ortak starter kullanan P01/P02/P04–P11/P13/P16 projeleri, **öğrencinin kendi ns-3.48 sisteminde başarılı P0/P1 pilotundan sonra** tam core deneylerini başlatabilir. Eşzamanlı merkezi denetim bu izin için bekleme koşulu değildir. [Pilot prosedürü](STUDENT_PILOT_GATE.md) · [Kalibrasyon v2](CLASSROOM_CALIBRATION_V2.md).

## K0 — Ortak altyapı (merkezî denetim açık)

- [x] Onaylı v2 JSON + SHA-256 kilidi yayımlandı; v1 tarihsel dosya olarak korundu.
- [x] Dry-run, mevcut sonuç koruması, SHA-256 ve işlemden önce onay kontrolleri tasarlandı.
- [x] Ortak starter'lar için geçici P0/P1 mini-matrix ve CSV doğrulama aracı eklendi.
- [x] Güncel **v2 + pilot** Python testleri GitHub Actions üzerinde **63/63 PASS**; gerçek ns-3.48 motoru kullanılmadı. [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48858290777).
- [x] GitHub Actions Ubuntu üzerinde **resmî ns-3.48 ile ortak C++ derleme ve atanmış 7 common proje için 16 gerçek pilot koşusu PASS**, P09 iki frekans bandı dahil. [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48861488848).
- [ ] P01 P0/P1 ve P06 pilotu için fiziksel özellik anlamlandırma denetimi yapıldı.

**Atanan 7 ortak proje için merkezi ns-3.48 minimum pilot doğrulaması PASS**. Bu, tam 50/80 koşuluk matrisleri, öğrenci kodunu, deney yorumlarını veya atanmamış 5 common projenin pilota kadar olan bütün konfigürasyonlarını doğrulamaz. Öğrencilerin kendi ortamlarındaki pilot PASS gerekliliği korunur.

## K1 — Öğrenci proje mekanizması ve kabul kanıtı

- Öğrenci değişkenin yalnız etikette değil, gerçek ns-3 yapılandırmasında değiştiğini sınar.
- P06: mesafe ve (n) ile KPI kayıtları + öğrenciye ait eşik algoritması ve sınır testleri.
- P07: mevcut 8 m sabit uzaklıktan kesin fiziksel kapsama yarıçapı iddia edilmez.
- P09: karma-bant n'nin ortak varsayım olduğu ve 1 m Friis loss'un banda göre değiştiği anlatılır.
- P11/P13: PHY/MCS ve standard yapılandırmasının geçerliliği proje bazında kontrol edilir.
- P08/P16: per-STA / time-binned analiz kodu öğrenciye bırakılır.

Öğrenci pilotu PASS, **bilimsel yorum veya öğrencinin yazması gereken kod tamamlandı** demek değildir.

## K2 — Özel başlangıçlar

| Proje | Önce gerekli minimum iskelet | Öğrencinin devam eden işi |
|---|---|---|
| P03 | İki hidden STA→AP, RTS OFF, UDP, temel CSV | RTS ON/OFF, retry/drop kanıtı |
| P12 | İki AP/BSS + iki STA grubu ve UDP aynı kanal **minimum same-channel kaynak ns-3.48 P0/P1 smoke PASS** | same/separate kanal planı, association kanıtı, per-BSS metrik |
| P14 | **QoS AP/STA + iki mantıksal UDP sınıfı; lightBE P0/P1 gerçek ns-3.48 smoke PASS** | Gerçek ToS→AC, heavyBE, per-class delay/PDR/throughput ve MAC trace |
| P15 | HE AP→çoklu STA downlink UDP, OFDMA OFF | scheduler ON/OFF, per-STA KPI, gerçek DL MU trace |

**P12 aynı-kanal başlangıç kodu gerçek ns-3.48 testinde P0/P1 PASS** ([kanıt](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850)); `separate` mekanizması öğrencide kalır. P14 minimum gerçek ns-3.48 lightBE P0/P1 smoke [PASS](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687); ToS→AC ve heavyBE öğrenci görevidir; P03/P15 için asgari özel starter ihtiyacı açık. Bu özel starter'lar mevcut ortak repo koşusunun PASS olmasıyla doğrulanmış sayılmaz. Öğrenciler beklerken rapor/analiz ve test hazırlığını ilerletebilir; gerekli minimum altyapı gecikmesi eğitmen sorumluluğudur.

## K3 — Teslim / değerlendirme

Öğrencinin private GitHub commit'leri, kendi kodlaması, pozitif ve sınır/negatif testi, raw CSV, rapor/analiz, `AI_USAGE.md` ve sözlü savunması incelenir. Kodu kaç satır yazdığı puan kriteri değildir. Dondurulmuş 16 deney matrisi ve mevcut 100 puanlık rubrik değişmez.

Bu belge makale hedefi veya bilimsel yayın için ayrı kapı içermez.
