# Özel / İleri Starter Stratejisi

Ortak `ns3/btu-calibrated-wifi.cc` çoğu projeyi kapsar. P03, P12, P14 ve P15 ise ilgili Wi-Fi mekanizmasını tek-AP baseline içinde yapay biçimde taklit etmek yerine resmî ns-3 örneklerinden başlar. Amaç öğrencinin zamanı altyapıyı sıfırdan kurmaya değil, araştırma sorusuna ayırmasıdır.

## P03 — Hidden Terminal / RTS-CTS

Birincil resmî başlangıç noktası:

- `examples/wireless/wifi-simple-ht-hidden-stations.cc`
- Doxygen: https://www.nsnam.org/doxygen/d0/d7f/wifi-simple-ht-hidden-stations_8cc_source.html

Eğitmen uyarlaması:

- propagation kurulumunu dersin P0/P1 calibrated log-distance yapısıyla değiştirmek;
- hidden-node geometry'yi sabitlemek;
- ortak result-schema CSV alanlarını üretmek;
- RTS/CTS durumunu proje factor'ü olarak dışarı açmak.

## P12 — İki BSS Arasında Co-channel Interference

Yararlı resmî referanslar:

- Wi-Fi user documentation / channel configuration;
- `examples/wireless/wifi-simple-interference.cc`;
- yalnız frekans-overlap etkilerini daha ayrıntılı modellemek gerekiyorsa `SpectrumWifiPhy` değerlendirilmelidir.

**11 Aralık güncellemesi:** Eğitmen [`p12-two-bss-starter.cc`](../ns3/p12-two-bss-starter.cc) içinde **iki gerçek AP, iki ayrı STA grubu, aynı-kanal UDP ve P0/P1** temelini hazırladı. Bu dosya **yalnız `same` modunu** uygular. `--channelPlan=separate`, gerçek BSSID/association denetimi ve per-BSS KPI hesapları öğrencinin görevidir. Eğitmenin [pilot aracı](../scripts/p12_starter_pilot.py) ve öğrencinin [4/20 koşuluk sürücüsü](../scripts/run_p12_matrix.py) ayrıdır. Ayrıntılı [P12 yönergesi](P12_STARTER_GUIDE.md).

Core karşılaştırma: same-channel vs separate-channel BSS. Topoloji sabit olmalıdır. Eğitmen minimum kaynak için **gerçek ns-3.48 build + same-P0/P1 UDP smoke PASS** kaydedildi ([GitHub Actions](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850)). Bu, öğrenci `separate` mekanizmasının tamamlandığı anlamına gelmez.

## P14 — EDCA / QoS

Birincil resmî başlangıç noktası:

- `examples/wireless/wifi-multi-tos.cc`
- `OnOffApplication` IPv4 `Tos` alanını destekler; trafik Wi-Fi QoS access category'lerine eşlenebilir.

**11 Aralık 2026 güncellemesi:** Eğitmen [p14-qos-starter.cc](../ns3/p14-qos-starter.cc) ile QoS destekli Wi-Fi 6 AP/STA ve iki **mantıksal** UDP akış sınıfı + lightBE P0/P1 temelini yayımladı. [İki-koşuluk pilot](../scripts/p14_starter_pilot.py) ve [öğrenci dört/yirmi koşuluk sürücüsü](../scripts/run_p14_matrix.py) ayrıdır. Öğrenciler [P14 kılavuzundaki](P14_STARTER_GUIDE.md) ToS→AC, heavyBE ve sınıf bazlı ölçüm görevlerini yapmalıdır. **Minimum starter voice önceliği veya EDCA queue kanıtı içermez.** **Eğitmen minimum P14 kaynağı gerçek ns-3.48 derlemesi ve lightBE-P0/P1 UDP smoke PASS** ([CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687)). Bununla birlikte gerçek EDCA kuyruk seçimi / heavyBE / class-wise metrikler öğrencinin görevidir.

## P15 — OFDMA

Birincil resmî başlangıç noktası:

- `examples/wireless/wifi-he-network.cc`
- `WifiMacHelper::SetMultiUserScheduler("ns3::RrMultiUserScheduler", ...)`

Core scope: iki client-density seviyesi altında DL OFDMA off vs on; aynı P0/P1 propagation çifti kullanılır. UL OFDMA/BSRP yalnız optional extension kapsamındadır.

## Wi-Fi 7 MLO

MLO zorunlu proje değildir; setup ve doğrulama yükü diğer projelerden belirgin biçimde yüksektir. Uygun bir grup core projesini reproducible biçimde tamamladıktan sonra +0…5 extension olarak değerlendirilebilir.
