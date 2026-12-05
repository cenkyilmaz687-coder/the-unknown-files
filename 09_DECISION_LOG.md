# THE UNKNOWN FILES
## DECISION LOG – KARAR KAYITLARI

### Proje başlangıcı
Tarih: 08.11.2026

Karar 001:
THE UNKNOWN FILES marka adı kabul edildi.

Karar 002:
Gizem ve araştırma belgeseli alanında içerik üretilecek.

Karar 003:
İlk aşamada YouTube Shorts formatına odaklanılacak.

Karar 004:
Türkçe ana içerik dili olacak.
İngilizce pazar için ayrıca içerik uyarlaması yapılacak.

Karar 005:
Ücretsiz araçlar öncelikli olacak.

Karar 006:
ChatGPT ve Claude ortak çalışma sistemi kurulacak.

### Yönetim yapısı

Proje sahibi:
Cenk

ChatGPT:
Strateji, araştırma, senaryo ve kalite kontrol.

Claude:
Teknik geliştirme, otomasyon ve bağımsız denetim.

### Karar kuralları
- Önemli kararlar kayıt altına alınacak.
- Fikir ayrılıkları gerekçeleriyle yazılacak.
- Kaynaklar kontrol edilecek.
- Proje sahibi son karar yetkisine sahip olacak.
- Ücretli işlemler ve yayın için onay alınacak.

### Yeni karar şablonu

Tarih:
Karar numarası:
Konu:
Öneren:
ChatGPT değerlendirmesi:
Claude değerlendirmesi:
Son karar:
Onaylayan:
Gerekçe:


### Güncel üretim kararları — 04.12.2026

Karar 007:
Her önemli iddia için en az bir güvenilir ve iddiayı doğrudan destekleyen kaynak yeterlidir. İkinci bağımsız kaynak zorunlu değildir.

Karar 008:
Ayrı insan kaynak onayı ve ayrı konu onayı kaldırıldı. Proje sahibi yalnızca tamamlanmış videoları izledikten sonra yayınlanacak olanları seçer.

Karar 009:
Türkiye kanalı Türkçe seslendirme ve İngilizce altyazı kullanır. Global kanal İngilizce seslendirme kullanır; Türkçe altyazı isteğe bağlıdır ve varsayılan olarak üretilmez.

Karar 010:
ChatGPT araştırma, teknik otomasyon, senaryo ve kalite kontrolünü yürütür. Claude yalnızca aynı değerlendirme paketinde bağımsız konu değerlendirmesi yapar; teknik değişiklik yapmaz.

Karar 011:
Karar 010'daki repo erişimi yasağı, yalnızca değerlendirme aktarımı için dar kapsamlı olarak güncellenmiştir. Claude, bağlı GitHub deposundan yalnızca şu iki dosyayı salt okunur biçimde açabilir:
- topic_selection/manual_evaluations/evaluation_package.json
- topic_selection/manual_evaluations/CLAUDE_EVALUATION_PROMPT.md

Claude başka hiçbir depo dosyasını, klasörünü, iş akışını, commit'i, branch'i, ChatGPT kısa listesini veya değerlendirmesini inceleyemez. Dosya oluşturamaz, değiştiremez, silemez, commit veya push yapamaz.

ChatGPT, ham aday havuzunu kanal konseptine göre en iyi 10 konuya indirir. Claude ve ChatGPT aynı 10 konuyu birbirlerinin değerlendirmelerini görmeden bağımsız değerlendirir ve kendi ilk üç tercihlerini belirler. Nihai üç konu yalnızca iki modelin ortak, uygun ilk üç tercihinden oluşur. Üç ortak uygun konu yoksa seçim ve video üretimi yapılmaz. GitHub yalnızca teknik doğrulama ve aktarım yapar; editoryal karar vermez.

Puanlama eşiği:
topic_selection/scoring_criteria.json dosyasında tanımlanan 3.5 minimum ağırlıklı puan eşiği geçerlidir; değerlendirme paketi bu kuralı taşır.
