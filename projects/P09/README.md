# P09 — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

> **11 Aralık 2026 — GÜNCEL v2 KARARI:** Beş ayrı grubun (125 kayıt; üç yüzde→yaklaşık dBm, iki doğrudan dBm) tahminleri eşit ağırlıkla kullanıldı: **P0=2.000000, P1=0.489060 (grup medyanı), P2=0.321420 (grup Q1), P3=1.650886 (grup Q3)**. 2,4/5 GHz için aynı n varsayımı ve frekansa özel 1m Friis kaybı uygulanır. **v1 tek-grup değerleri geçersizdir**. [Ayrıntılı güncel politika](../../docs/CLASSROOM_CALIBRATION_V2.md). Aşağıdaki eski 5 GHz ve dört grup koşulları tarihsel tasarımdır; güncel ders sürümü için uygulanmaz.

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

**Güncel yorum (v2):** Sınıf n parametresi 2,4 ve 5 GHz kaynaklarını birleştiren beş grubun medyanıdır. İki bantta ortak n varsayılır, sadece Friis 1m reference loss frekansa göre değiştirilir; doğrudan çapraz bant saha validasyonu değildir.
