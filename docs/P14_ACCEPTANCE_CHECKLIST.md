# P14 — EDCA / QoS öğrenci kabul kontrol listesi

**Atama:** Grup 7. Bu bir **kabul/test listesi**, tamamlanmış çözüm veya öğrencinin kullanacağı hazır ToS→AC kodu değildir. [Başlangıç kılavuzu](P14_STARTER_GUIDE.md) · [Özgün öğrenci görevleri](../projects/P14/STUDENT_TASKS.md).

## Ortam ve model

- [ ] ns-3 **3.48**, kullanılan public starter commit SHA, private öğrenci commit SHA ve C++ kaynak kodu korunmuş.
- [ ] `class_calibration_v2` kullanılmış: P0 `n=2`, P1 `n=0.489060`; 5 GHz 1m Friis ≈46.427183 dB ve karma bant n varsayımı raporda açıklanmış.
- [ ] `projects/P14/matrix.json` **değiştirilmemiş**: `lightBE-P0`, `lightBE-P1`, `heavyBE-P0`, `heavyBE-P1` × run 1–5 (20 sonuç).

## Gerçek QoS ve trafik

- [ ] AP ve 10 STA'da QoS destekli 802.11ax MAC çalışıyor.
- [ ] Logic voice UDP ve BE UDP farklı portlardan **gerçek paket** gönderiyor; sadece isim/etiket yok.
- [ ] Voice uygulamasının **ToS/user-priority değerinin** 802.11 MAC üzerinde beklenen EDCA **Access Category** seçimine yansıdığı, güvenilir **queue/MPDU trace veya MAC yapılandırma kanıtıyla** doğrulanıyor.
- [ ] BE akışının beklenen AC kuyruğunda taşındığı gösteriliyor. Sadece `Tos` ayarlama kodu veya CSV'de `AC_VO` etiketi yeterli değil.
- [ ] Her iki sınıfın UDP veri yönü, hedef IP/port ve akış kimlikleri raporda belgelenmiş.
- [ ] `lightBE` ve `heavyBE` senaryolarında **voice offered load aynı**; yalnız **BE offered load** açıkça belirlenmiş değere yükseliyor. P0/P1 arasında ekstra faktör değişmiyor.
- [ ] Kanal, standard, TxPower, STA/topoloji, packetSize, simTime, seed/run bütün karşılaştırmalarda sabit.

## Sınıf bazlı ölçüm

- [ ] Ayrı voice/BE **tx/rx packets**, throughput, PDR, gecikme CSV alanları üretiliyor.
- [ ] Voice throughput + BE throughput ≈ aggregate IP throughput (aynı byte/interval tanımı).
- [ ] PDR `100 × rxPackets / txPackets` ile doğrulanıyor; tx=0 durumu **tanımsız** olduğu halde iyi sonuç gibi etiketlenmiyor.
- [ ] FlowMonitor IP başlıklarını saydığı için **IP-level throughput** ve gerçek application payload **goodput** farklıysa ayrım belirtiliyor.
- [ ] En az bir olumlu ve bir olumsuz/sınır testi var; örneğin yanlış AC eşlemesi, yanlış BE yükü veya 0 paket durumunun saptanması.
- [ ] Delay ve PDR'nin mantıklı aralıkları test ediliyor; voice'un BE'den her koşulda üstün olması **zorunlu PASS ölçütü değil**.

## Çalıştırma ve teslim

- [ ] Eğitmen `p14_starter_pilot.py` ile 2 koşuluk P0/P1 minimum başlangıç kontrol edildi.
- [ ] Öğrencinin **kendi kaynak kodu** ile `run_p14_matrix.py --smoke`: 4/4 PASS; AC mekanizması da ayrıca gösterilmiş.
- [ ] `run_p14_matrix.py --full`: 20/20 PASS; ham CSV, manifest, Git commit ve kalibrasyon hash'i korunmuş.
- [ ] En az bir grafik (ör. voice/BE delay vs light/heavy), teknik yorum, kaynak kod, otomatik testler, çalışma komutları ve `AI_USAGE.md` private repoda mevcut.

**Sorumluluk sınırı:** Eğitmen sadece QoS-capable AP/STA + iki mantıksal UDP sınıfı + `lightBE` P0/P1 başlangıcını sağlar. **ToS→AC eşlemesi, heavyBE kontrolü, sınıf bazlı metrik ve kabul testleri öğrencinin geliştirme görevidir.** Makale ve yeni laboratuvar ölçümü gerekli değildir.
