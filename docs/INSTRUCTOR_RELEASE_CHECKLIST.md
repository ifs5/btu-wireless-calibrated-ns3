# Eğitmen kalite kontrolleri ve öğrenci deney izni — 11 Aralık 2026

**Karar:** Ortak starter kullanan 12 projede **öğrencinin kendi ortamındaki PASS P0/P1 pilotu**, tam matrisi çalıştırmasına izin verir. **Merkezî eğitmen smoke-test veya release etiketi beklenmez.** Bu, merkezi kalite kontrolünün tamamlandığını söylemek değildir. [Öğrenci pilot yönergesi](STUDENT_PILOT_GATE.md).

## 1. Öğrenciye yönelik mevcut imkânlar

- [x] Beş-grup `class_calibration_v2.json` ve aktarım kilidi GitHub'da yayımlandı.
- [x] 12 ortak proje için P0/P1 eşleşmiş minimal pilot aracı yazıldı (`scripts/student_pilot.py`).
- [x] Eski kalibrasyon v1'e bağlı bekleme yönergeleri güncellendi.
- [ ] Her öğrenci grubunun kendi yerel P0/P1 pilotu **PASS**; bu durum ancak o öğrenciye ait çıktıdan anlaşılır.
- [ ] Her grup kendi Pxx `STUDENT_TASKS.md` geliştirmesini, kabul testini ve analizini tamamladı.

## 2. Eğitmen bağımsız kalite kontrolleri — **öğrenciyi bekletmeyen**

- [x] `python3 -m unittest discover -s tests -v`: **63/63 PASS** (GitHub Actions, 11 Aralık 2026). Bu **fake ns-3/Python** doğrulamasıdır, gerçek ns-3.48 çalışma testi değildir. [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48858290777).
- [x] Ayrı GitHub Actions Ubuntu ortamında **resmî ns-3.48 ortak C++ derleme + 7 atanmış common proje için toplam 16 P0/P1 gerçek koşu PASS** (P09 iki bantta 4). [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48861488848).
- [x] **Pilot CSV `validate_results.py`, P0/P1 n/bant/Friis/KPI ve manifest varlığı kontrolleri PASS** (7 atanmış common proje). [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48861488848).
- [ ] **Tam matris** için `aggregate_results.py`, tam sonuç manifest hash zinciri ve fiziksel anlamlılık ayrı kabul edilmedi; bu CI 16 pilot koşusunu sınar.
- [x] **Atanan 7 common proje** (P01/P02/P04/P05/P06/P08/P09) için P0/P1 gerçek pilotlar PASS. [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48861488848).
- [ ] Atanmamış 5 common projenin (P07/P10/P11/P13/P16) gerçek ns-3.48 pilotları henüz bu kontrol kapsamında yapılmadı; **aktif öğrencileri engellemez**.
- [ ] Tam öğrenci starter release etiketi/dondurulması (isteğe bağlı; geriye dönük zorunlu değil).
- [ ] Public repo ve private öğrenci çalışma ağacı/AI kullanım kuralları duyuruldu.

## 3. Özel starter gerektiren projeler — **ayrı teknik risk**

- [ ] P03 hidden terminal ve RTS/CTS asgari başlangıcı.
- [x] P12 iki-BSS **aynı-kanal minimum C++ kaynak kodu** ve öğrenci başlatma yönergesi yayımlandı. [P12 kılavuzu](P12_STARTER_GUIDE.md).
- [x] P12 minimum C++ kaynağı **gerçek ns-3.48 üzerinde build ve iki P0/P1 UDP smoke PASS**; same-P0 **20.457498 Mbps**, same-P1 **20.458480 Mbps**. Separate modunun öğrenci TODO nedeniyle reddi doğrulandı. [CI kaydı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850).
- [ ] P12 öğrenci `same/separate` kanal doğruluğu, association ve BSS metrik testleri (öğrenci sorumluluğu).
- [x] P14 **QoS AP/STA + iki mantıksal UDP sınıfı + lightBE P0/P1 minimum C++ kaynağı**, pilot araçları ve öğrenci yönergesi yayımlandı. [P14 kılavuzu](P14_STARTER_GUIDE.md).
- [x] P14 minimum C++ kaynağının **gerçek ns-3.48 derlemesi ve lightBE P0/P1 UDP smoke PASS**; P0 **20.455533 Mbps**, P1 **20.456515 Mbps** ve pozitif UDP teslimi. `heavyBE` modu öğrenci görevi olarak fail-closed reddedildi. [CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687).
- [ ] P14 öğrencinin ToS→AC, heavyBE ve sınıf bazlı metrikleriyle dört senaryolu pilot / 20 koşu (öğrenci görevi).
- [ ] P15 HE downlink/OFDMA başlangıcı ve gerçek MU kanıtı.

Bu dört proje için ortak `run_matrix.py` ve `student_pilot.py` geçerli değildir. Tam deney izni, asgari proje mekanizması üzerinde ayrıca doğrulama gerektirir; öğrenci mevcut hazırlık ve analiz işlerine devam edebilir.

## 4. Kapanış kanıtı

Öğrenci pilotu geçtiyse: pilot CSV + manifest + `Pxx_pilot_check.json` ve commit bilgisi. Sonraki core: raw CSV + manifest + validator/summary + projeye özgü test/rapor.

Yüzde→dBm dönüştürme ve karma bantların ortak n altında birleştirilmesi **yalnız eğitim modeli** içindir; bilimsel yayın veya saha doğrulaması amacı yoktur. Öğrencilerden yeni saha ölçümü istenmiyor.
