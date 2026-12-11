# P12 — İki WLAN Arasında Co-channel Interference: Uygulama Görevleri

**Proje:** Advanced · **Zorunlu core:** 20 run · **Durum:** Görev sözleşmesi; henüz çözüm kodu değildir.

## 1. Araştırma sorusu — eğitmen verdi
Komşu same-channel BSS, separated-channel baseline’a göre performansı ne kadar düşürür ve calibration bu sonucu değiştirir mi?

**Birincil değişken:** `channel plan` — seçilecek seviyeler zaten [matrix.json](matrix.json) içinde verilmiştir. Bunları değiştirmenize gerek yok.

## 2. Eğitmenin sağlayacağı en küçük çalışan temel
Eğitmen iki AP, onlara bağlı iki ayrı STA kümesi, aynı-kanal UDP, P0/P1 ve aggregate CSV içeren **[minimum P12 başlangıcını](../../ns3/p12-two-bss-starter.cc)** yayımladı. Kendi sisteminizde [P12 aynı-kanal pilotunu](../../docs/P12_STARTER_GUIDE.md) çalıştırabilirsiniz.

**Önemli:** Bu yalnız çalışmaya başlama iskeletidir. `channelPlan=separate` bilerek çalışmaz; ayrı PHY kanalının uygulanması, gerçek BSSID/association kanıtı ve per-BSS sayaçları öğrencinin geliştirme görevidir. Ortak `run_matrix.py` P12 için kullanılmaz. **Gerçek ns-3.48 minimum P0/P1 aynı-kanal smoke-test PASS** ([kanıt](https://github.com/ifs5/btu-wireless-calibrated-ns3/actions/runs/48773618850)). Bu, öğrencinin geliştireceği separate-channel ve per-BSS modüllerinin doğrulaması değildir.

## 3. Öğrencinin geliştireceği işlev
Same/separate channel planını uygula, gerçek BSSID/association kontrolü ekle, BSS başına throughput/PDR CSV üret.

Grup 9 ve 10 için ortak [mekanizma kabul kontrol listesi](../../docs/P12_ACCEPTANCE_CHECKLIST.md) uygulanacaktır.

Bu işlev için **kaynak kodu** ve kullanılan derleme/çalıştırma komutu saklanmalıdır; yalnız hazır script/matrix koşturmak tamamlanmış proje değildir.

## 4. Kabul testi
Ayrı BSSID ve STA kümeleri doğrulanır; kanal örtüşmesi duruma uygun; per-BSS sayaçların toplamı tutarlıdır.

Öğrenciler en az bir **pozitif** ve bir **sınır/olumsuz** durumun sonucunu raporlar. Testlerin kendi kodları özel gruba aittir; eğitmen burada çözümü vermiyor.

## 5. Çıktı ve açıklama
Kaynak kod değişiklikleri, kabul testi, dondurulmuş koşulara ait ham veri, en az bir proje grafiği, analizin yeniden üretme komutu, bilimsel yorum ve `AI_USAGE.md` private repo'ya konur.

**Dikkat:** Minimum başlangıç yalnız `same` modunu çalıştırır. Öğrenci `separate` ve gerçek BSS karşılaştırmasını kendisi geliştirmelidir. Resmî `wifi-simple-interference` örneği de kendi başına tamamlanmış P12 projesi değildir.

**Takvim:** 7. hafta teknik öngörü ve başlangıç demo; 8–11. hafta geliştirme ve test; 13. hafta final repo ve rapor.

Bağlantılar: [Konu açıklaması](README.md) · [Matrix](matrix.json) · [Tüm görevler](../../docs/STUDENT_WORK_CONTRACTS.md).
