# P12 — Öğrenci mekanizma kabul listesi (Grup 9 ve Grup 10)

**Bu bir ölçme/değerlendirme kontrol listesidir, çözüm kodu değildir.** [Minimum iki-BSS starter ve komutlar](P12_STARTER_GUIDE.md) · [P12 görev sözleşmesi](../projects/P12/STUDENT_TASKS.md).

## Altyapı ve sürüm

- [ ] ns-3 **3.48**, starter Git commit'i, öğrencinin özel C++ kaynak SHA/commit'i kaydedilmiş.
- [ ] `class_calibration_v2` kullanılıyor: P0 **n=2.0**, P1 **n=0.489060**. 5 GHz'de `ReferenceLoss≈46.427183 dB` (1m Friis); n aynı-bant aktarım varsayımı.
- [ ] Frozen `projects/P12/matrix.json` değiştirilmemiş; sonuçlarda **same-P0/same-P1/separate-P0/separate-P1 × run 1–5** bulunuyor.

## İki BSS ve gerçek kanal konfigürasyonu

- [ ] **İki farklı AP MAC/BSSID** ile iki farklı SSID; her biri amaçlanan STA kümesine hizmet veriyor.
- [ ] Beş STA'nın BSS A'ya, beş STA'nın BSS B'ye **association** yaptığının çalışma zamanı / trace kanıtı var. Sadece SSID yazmak yeterli değil.
- [ ] **same:** Her iki BSS aynı **5 GHz / 20 MHz kanal** üzerinde. STA ve AP PHY kanal ayarları uyumlu; kullanılan kanal numarası/merkez frekansı/logu raporda.
- [ ] **separate:** İki BSS çakışmayan kanallara gerçekten ayarlanmış. Sonuç CSV'sindeki `channel_plan=separate` etiketi tek başına ispat değildir.
- [ ] STA konumları, AP mesafesi, PHY standardı, TxPower, yük, paket boyutu ve seed/run **channel plan arasında aynı** kalıyor.
- [ ] Eş-kanal paylaşımının fiziksel mekanizması ns-3 modelinde gerçekten mevcut; yalnız iki bağımsız, radyo açısından bağlantısız network yaratılmadı.

## Öğrencinin ölçüm/kod katkısı

- [ ] Her BSS için ayrı **tx/rx paketleri, throughput, PDR ve gecikme** raporlanıyor.
- [ ] `FlowMonitor.rxBytes` IP başlıklarını içerir; bu nedenle IP-layer throughput ile application payload goodput farklıdır. Metrik tanımları raporda açık. İstasyon/grup eşlemesi için kaynak IP/port/BSSID kanıtı korunuyor.
- [ ] Per-BSS teslim edilen byte/packet toplamları ortak aggregate ile tutarlı; boş/0 paket durumunda tanımsız PDR yanlışlıkla %0 başarı diye yorumlanmıyor.
- [ ] Jain fairness hangi akışların üzerinden hesaplandığıyla açıklanmış; iki BSS'yi karıştıran bir sayaç hatası yok.
- [ ] En az bir pozitif, bir sınır/olumsuz test var: örneğin eşleşmeyen kanal ayarı, yanlış BSSID veya 0 paket durumunun doğru saptanması.
- [ ] FlowMonitor `lostPackets` doğrudan **collision count** diye yorumlanmıyor.

## Deney ve sonuç

- [ ] Öğrencinin geliştirdiği kaynak ile `run_p12_matrix.py --smoke` 4/4 PASS; kaynak/kalibrasyon SHA dosyaları kayıtlı.
- [ ] Mekanizma kabul testleri tamamlandıktan sonra `run_p12_matrix.py --full` 20/20 PASS; **raw CSV** ve manifest değiştirilmeden saklandı.
- [ ] P0/P1, same/separate ve BSS-A/BSS-B sonuçları ayrı etiketli; en az bir grafik ve ders düzeyinde teknik yorum var.
- [ ] Farklı kanalların mutlaka daha iyi sonuç vermesi **zorunlu PASS ölçütü değil**; elde edilen sonuç açıklanmalı.
- [ ] Kaynak kod, test, yeniden üretim komutları, repo commit, README/rapor ve `AI_USAGE.md` private repoda var.

**Sorumluluk sınırı:** Eğitmen minimum `same` co-channel starter sunar. `separate` gerçek PHY kanal planı, association kanıtı, per-BSS KPI ve testler öğrencinin sorumluluğundadır. Araştırma makalesi veya yeni saha ölçümü beklenmez.
