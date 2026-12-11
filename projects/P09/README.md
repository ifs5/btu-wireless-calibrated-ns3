# P09 — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

> **11 Aralık 2026 — Güncel ders kararı:** Makale hedefi bulunmuyor; yeni saha ölçümü zorunlu değil. Ortak değerler **P0=2, P1=2.318706, P2=2.181795, P3=2.632628**. P1 tek 2,4 GHz dBm kaynağından geldiği için gerçek sınıf medyanı değil; P2/P3 tek-kaynak duyarlılık seviyeleridir. 5 GHz için aynı-n aktarım varsayımı ve frekansa özgü 1m Friis uygulanır. [Güncel kalibrasyon yönergesi](../../docs/CLASSROOM_CALIBRATION_V1.md). **Aşağıdaki eski 5 GHz / dört laboratuvar grubu kalibrasyon anlatımı tarihsel plandır; bu ders sürümünde uygulanmaz.**

**Aile:** PHY / Propagation  
**Zorluk seviyesi:** Intermediate  
**Core run bütçesi:** yaklaşık 40 run

## Araştırma sorusu

Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 ve 5 GHz nasıl karşılaştırılır?

## Birincil factor

`bandGHz`: 2.4, 5.0

## Zorunlu metric'ler

throughput; PDR; delay; coverage trend

## Ortak zorunluluk

En az **P0 textbook propagation** (`n=2`) ile **P1 class-calibrated propagation** (`n=median`) karşılaştırılmalıdır. Frozen seed/run politikası kullanılmalı ve raw CSV sonuçları korunmalıdır.

## Starter

`common` starter (`ns3/btu-calibrated-wifi.cc`)

## Optional +0…5 extension

5-GHz exponent’i yeniden kullanmak yerine kontrollü bir 2.4-GHz reference dataset toplayıp fit edin.

## Sınıf ortak araştırmasına katkısı

Cross-band calibration metodolojisi.

Core experiment matrix için `matrix.json` dosyasını kullanın. Core matrix üzerinde onaysız değişiklik yapmayın.

## Öğrencinin geliştireceği işler

Atanan projede hazır verilecek minimum kod, sizin geliştirmeniz gereken işlev ve değerlendirmede aranacak testler için **[STUDENT_TASKS.md](STUDENT_TASKS.md)** dosyasını okuyun. Yalnız mevcut matrix'i çalıştırmak proje için yeterli değildir.
