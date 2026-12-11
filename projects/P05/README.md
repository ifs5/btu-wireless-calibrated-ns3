# P05 — Kalibrasyon Gerçekten Fark Yaratıyor mu?

> **11 Aralık 2026 — Güncel ders kararı:** Makale hedefi bulunmuyor; yeni saha ölçümü zorunlu değil. Ortak değerler **P0=2, P1=2.318706, P2=2.181795, P3=2.632628**. P1 tek 2,4 GHz dBm kaynağından geldiği için gerçek sınıf medyanı değil; P2/P3 tek-kaynak duyarlılık seviyeleridir. 5 GHz için aynı-n aktarım varsayımı ve frekansa özgü 1m Friis uygulanır. [Güncel kalibrasyon yönergesi](../../docs/CLASSROOM_CALIBRATION_V1.md). **Aşağıdaki eski 5 GHz / dört laboratuvar grubu kalibrasyon anlatımı tarihsel plandır; bu ders sürümünde uygulanmaz.**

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
