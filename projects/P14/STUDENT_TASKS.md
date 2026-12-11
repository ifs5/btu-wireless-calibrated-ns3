# P14 — Karma Trafikte EDCA / QoS: Uygulama Görevleri

**Proje:** Advanced · **Zorunlu core:** 20 run · **Durum:** Görev sözleşmesi; henüz çözüm kodu değildir.

## 1. Araştırma sorusu — eğitmen verdi
Best-effort traffic aynı calibrated WLAN için rekabet ederken EDCA delay-sensitive trafiği ne ölçüde korur?

**Birincil değişken:** `traffic mix / access category` — seçilecek seviyeler zaten [matrix.json](matrix.json) içinde verilmiştir. Bunları değiştirmenize gerek yok.

## 2. Eğitmenin sağlayacağı en küçük çalışan temel
Eğitmen QoS-capable 802.11ax AP–STA, iki **mantıksal UDP trafik ailesi**, `lightBE` ve P0/P1 içeren [minimum C++ iskeletini](../../ns3/p14-qos-starter.cc) yayımladı. [P14 başlangıç ve çalıştırma kılavuzu](../../docs/P14_STARTER_GUIDE.md).

**Önemli:** Minimum kaynakta her iki trafik ailesi de varsayılan ToS ile çalışır; gerçek EDCA AC eşlemesi **henüz uygulanmış değildir**. `heavyBE` modu, MAC kuyruğu/AC kanıtı ve sınıf bazlı metrikler öğrenci görevidir. **Eğitmen minimum başlangıcının gerçek ns-3.48 C++ build ve lightBE-P0/P1 UDP smoke sonucu PASS** ([CI kanıtı](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48857399687)). Bu, öğrencinin geliştireceği ToS→AC, heavyBE ve per-class ölçümlerinin tamamlandığı anlamına gelmez.

## 3. Öğrencinin geliştireceği işlev
ToS/user priority→EDCA AC eşlemesini kodla; light/heavy BE offered load kontrolü ekle; trafik sınıfı bazlı gecikme/PDR/goodput ölç.

[P14 kabul kontrol listesi](../../docs/P14_ACCEPTANCE_CHECKLIST.md) Grup 7 için geçerlidir.

Bu işlev için **kaynak kodu** ve kullanılan derleme/çalıştırma komutu saklanmalıdır; yalnız hazır script/matrix koşturmak tamamlanmış proje değildir.

## 4. Kabul testi
AC etiketleri doğrulanır; yalnız BE yükü değişir; per-class sayıların toplamı tutarlı; voice mutlaka üstün olmalı koşulu yok.

Öğrenciler en az bir **pozitif** ve bir **sınır/olumsuz** durumun sonucunu raporlar. Testlerin kendi kodları özel gruba aittir; eğitmen burada çözümü vermiyor.

## 5. Çıktı ve açıklama
Kaynak kod değişiklikleri, kabul testi, dondurulmuş koşulara ait ham veri, en az bir proje grafiği, analizin yeniden üretme komutu, bilimsel yorum ve `AI_USAGE.md` private repo'ya konur.

**Dikkat:** ToS alanını ayarlamak tek başına doğru QoS queue kullanıldığının kanıtı değildir.

**Takvim:** 7. hafta teknik öngörü ve başlangıç demo; 8–11. hafta geliştirme ve test; 13. hafta final repo ve rapor.

Bağlantılar: [Konu açıklaması](README.md) · [Matrix](matrix.json) · [Tüm görevler](../../docs/STUDENT_WORK_CONTRACTS.md).
