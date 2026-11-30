# THE UNKNOWN FILES
## ANALYTICS – PERFORMANS TAKİBİ

### 1. Amaç
Türkiye ve Global kanallarını ayrı izlemek, performansı gerçek YouTube Studio verileriyle ölçmek ve içerik stratejisini kanıtlı bulgulara göre geliştirmek.

### 2. Takip edilecek veriler
- Video başlığı, video ID, yayın tarihi, dil ve kanal
- 24 saat, 7 gün ve 28 gün görüntülenme
- Gösterim ve gösterim tıklanma oranı (CTR)
- Shorts için izlemeyi seçenler / kaydırıp geçenler
- İlk 30 saniye izleyici tutma (uygunsa)
- Ortalama görüntüleme süresi ve ortalama izlenme yüzdesi
- Kazanılan aboneler
- Beğeniler, yorumlar ve paylaşımlar
- Üretim süresi ve üretim maliyeti

### 3. İlk sürüm: YouTube Studio CSV içe aktarma
Canlı kanal bağlantısı kurulana kadar veriler YouTube Studio'dan alınarak standart CSV şablonuna aktarılır: performance_template.csv.

Rapor komutu:
python 08_ANALYTICS/analyze_performance.py --input 08_ANALYTICS/performance_template.csv --out 08_ANALYTICS/performance_report.md

CSV alanları boş bırakılabilir; video ID, kanal, dil, başlık ve 28 günlük görüntülenme zorunludur. Dil tr veya en olmalıdır.

### 4. Metriklerin doğru yorumlanması
- Gösterim CTR'si uzun videolarda kullanılır.
- Shorts izlemeyi seçme/kaydırma oranı farklı bir metriktir; CTR yerine geçmez.
- Shorts ortalama izlenme yüzdesi döngü nedeniyle %100'ü aşabilir.
- İlk 30 saniye tutma oranı yalnızca uygun video verisi varsa girilir.
- Ortalama izlenme yüzdesi 28 günlük görüntülenmeyle ağırlıklandırılır.
- Tek rapor eğilim göstermez; trend için aynı videoların farklı tarihlerdeki karşılaştırılabilir kayıtları gerekir.

### 5. Değerlendirme ve raporlama
En başarılı videoların ortak özellikleri araştırılır. Düşük performanslı videolarda başlık, ilk saniyeler, anlatım, görsel ve süre ayrı incelenir. Türkiye ve Global kanalları ayrı değerlendirilir.

### 6. Veri doğruluğu ve sınırlar
YouTube Studio verileri esas alınır. Araç yalnızca kullanıcı tarafından sağlanan CSV dosyasını işler; YouTube hesabına doğrudan bağlanmaz ve veri uydurmaz. Tahminler gerçek performans verisi gibi sunulmaz. Otomatik yayınlama yoktur.
