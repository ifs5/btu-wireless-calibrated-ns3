# P12 — İki WLAN Arasında Co-channel Interference

**Aile:** Interference / Topology  
**Zorluk seviyesi:** Advanced  
**Core run bütçesi:** yaklaşık 20 run

## Araştırma sorusu

Komşu same-channel BSS, separated-channel baseline’a göre performansı ne kadar düşürür ve calibration bu sonucu değiştirir mi?

## Birincil factor

`channel plan`: same-channel, separate-channel

## Zorunlu metric'ler

per-BSS throughput; delay; PDR; fairness

## Ortak zorunluluk

En az **P0 textbook propagation** (`n=2`) ile **P1 class-calibrated propagation** (`n=median`) karşılaştırılmalıdır. Frozen seed/run politikası kullanılmalı ve raw CSV sonuçları korunmalıdır.

## Starter

Eğitmenin iki AP / iki STA kümesi / **aynı-kanal UDP + P0/P1** minimum C++ kaynağı hazırdır: [`ns3/p12-two-bss-starter.cc`](../../ns3/p12-two-bss-starter.cc). **Ayrı kanal modu ve BSS başına analiz bilerek hazır değildir**; öğrenci geliştirecek. Kaynak kod, pilot komutları, özel 20-koşu sürücüsü ve iş bölümü: [P12 başlangıç kılavuzu](../../docs/P12_STARTER_GUIDE.md) ve [öğrenci kabul listesi](../../docs/P12_ACCEPTANCE_CHECKLIST.md). Ortak tek-AP runner ile çalıştırmayın.

## Optional +0…5 extension

BSS separation veya asymmetric load sweep yapın.

## Sınıf ortak araştırmasına katkısı

Co-channel sonucunun calibration’a duyarlılığı.

Core experiment matrix için `matrix.json` dosyasını kullanın. Core matrix üzerinde onaysız değişiklik yapmayın.

> Bu specialized matrix bir deney spesifikasyonudur; common single-AP runner tarafından bilerek çalıştırılmaz.

## Öğrencinin geliştireceği işler

Atanan projede hazır verilecek minimum kod, sizin geliştirmeniz gereken işlev ve değerlendirmede aranacak testler için **[STUDENT_TASKS.md](STUDENT_TASKS.md)** dosyasını okuyun. Yalnız mevcut matrix'i çalıştırmak proje için yeterli değildir.
