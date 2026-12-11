# Proje Kataloğu

Tüm projeler en az **P0 textbook** ve **P1 class-calibrated** propagation durumlarını karşılaştırır. **P05'te P2 (Q1) ve P3 (Q3) de zorunlu core koşuldur.** Sınıf 30 öğrenci ise 15 ikili grup, 16 projeden 15'ini alır. Core run bütçeleri gerekli tekrarları içerir.

| ID | Proje | Seviye | Core run | Starter |
|---|---|---|---:|---|
| P01 | İstemci Yoğunluğu ve WLAN Doyumu | Standard | 50 | common |
| P02 | Offered Load ve Doyum Eşiği | Standard | 50 | common |
| P03 | Hidden Terminal ve RTS/CTS | Intermediate | 20 | özel/resmî örnek uyarlaması |
| P04 | Paket Boyutu ve MAC Verimliliği | Standard | 50 | common |
| P05 | Kalibrasyon Gerçekten Fark Yaratıyor mu? | Intermediate | 80 | common |
| P06 | Mesafe ve Ağ Performansı | Standard | 50 | common |
| P07 | Tx Power, Coverage ve Verimlilik | Standard | 50 | common |
| P08 | Küçük İç Mekânda AP Yerleşimi | Intermediate | 30 | common room topology |
| P09 | Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz | Intermediate | 40 | common |
| P10 | Channel Width Trade-off | Intermediate | 30 | common |
| P11 | Rate Adaptation vs Sabit MCS | Intermediate | 40 | common |
| P12 | İki WLAN Arasında Co-channel Interference | Advanced | 20 | özel/resmî örnek uyarlaması |
| P13 | Yoğun Yükte Wi-Fi 5 vs Wi-Fi 6 | Intermediate | 40 | common |
| P14 | Karma Trafikte EDCA / QoS | Advanced | 20 | özel/resmî örnek uyarlaması |
| P15 | Yoğun 802.11ax Ortamında OFDMA | Advanced | 20 | özel/resmî örnek uyarlaması |
| P16 | Kalibre Coverage Gradient Boyunca Mobility | Intermediate | 30 | common mobility |

Sınıf genelindeki toplam core simulation bütçesi: **620 run**.

Ayrıntılı research question, factor/values, metric, optional extension ve ders kapsamı bilgileri `project_catalog.csv`, `project_catalog.json` ve her `projects/Pxx/README.md` dosyasında bulunur.

## Öğrenci kod geliştirme görevleri

Her Pxx için eğitmen minimum baseline'ı, öğrencinin geliştireceği işlev ve somut kabul testleri [STUDENT_WORK_CONTRACTS.md](STUDENT_WORK_CONTRACTS.md) belgesinde bulunur. Bu bir hazır çözüm değildir.

**11 Aralık 2026:** Ortak starter kullanan 12 projede öğrenci [P0/P1 pilotu PASS](STUDENT_PILOT_GATE.md) aldıktan sonra tam deneylerine devam edebilir. Merkezî eğitmen smoke-test kapanışı beklenmez. P03/P12/P14/P15 özel starter istisnasıdır.
