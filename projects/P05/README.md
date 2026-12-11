# P05 — Kalibrasyon Gerçekten Fark Yaratıyor mu?

> **11 Aralık 2026 — GÜNCEL v2 KARARI:** Beş ayrı grubun (125 kayıt; üç yüzde→yaklaşık dBm, iki doğrudan dBm) tahminleri eşit ağırlıkla kullanıldı: **P0=2.000000, P1=0.489060 (grup medyanı), P2=0.321420 (grup Q1), P3=1.650886 (grup Q3)**. 2,4/5 GHz için aynı n varsayımı ve frekansa özel 1m Friis kaybı uygulanır. **v1 tek-grup değerleri geçersizdir**. [Ayrıntılı güncel politika](../../docs/CLASSROOM_CALIBRATION_V2.md). Aşağıdaki eski 5 GHz ve dört grup koşulları tarihsel tasarımdır; güncel ders sürümü için uygulanmaz.

**Aile:** Propagation / Validation  
**Zorluk seviyesi:** Intermediate  
**Core run bütçesi:** yaklaşık 80 run

## Araştırma sorusu

Measurement-calibrated log-distance model, textbook `n=2` modele göre tahmin edilen received-performance trendlerini ne ölçüde değiştirir?

## Birincil factor

`propagation model`: P0, P1, P2, P3

## Zorunlu metric'ler

RSSI/received-power trend (mümkünse); throughput; PDR; delay; model sensitivity

## Ortak zorunluluk

En az **P0 textbook propagation** (`n=2`) ile **P1 class-calibrated propagation** (`n=median`) karşılaştırılmalıdır. Frozen seed/run politikası kullanılmalı ve raw CSV sonuçları korunmalıdır.

## Starter

`common` starter (`ns3/btu-calibrated-wifi.cc`)

## Optional +0…5 extension

Hold-out measurements ile RMSE validation ekleyin.

## Sınıf ortak araştırmasına katkısı

Calibration/validation makalesinin temel work package’ı.

Core experiment matrix için `matrix.json` dosyasını kullanın. Core matrix üzerinde onaysız değişiklik yapmayın.

## Öğrencinin geliştireceği işler

Atanan projede hazır verilecek minimum kod, sizin geliştirmeniz gereken işlev ve değerlendirmede aranacak testler için **[STUDENT_TASKS.md](STUDENT_TASKS.md)** dosyasını okuyun. Yalnız mevcut matrix'i çalıştırmak proje için yeterli değildir.

**Güncel yorum (v2):** P2/P3 gerçekten beş öğrenci grubunun tahmini n değerlerinin alt/üst çeyreğidir; grupların % proxy/kaynak farklılıkları nedeniyle bu çeyrekler fiziksel güven aralığı değildir.
