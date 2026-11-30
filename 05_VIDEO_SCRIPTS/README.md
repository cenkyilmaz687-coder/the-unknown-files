# THE UNKNOWN FILES
## VIDEO SCRIPT SYSTEM

### 1. Amaç
Bütün videoların aynı profesyonel araştırma ve anlatım standartlarında hazırlanması.

### 2. Senaryo bölümleri
1. Video başlığı
2. İçerik kategorisi
3. Hedef dil
4. Hedef süre
5. İlk 2 saniyelik giriş
6. Ana anlatım
7. Araştırma bulguları
8. Sonuç ve merak uyandıran soru
9. Kapanış cümlesi

### 3. Shorts standartları
- Hedef süre 45–60 saniye.
- İlk 2 saniyede güçlü merak unsuru.
- Gereksiz giriş kullanılmayacak.
- Anlatım doğal ve akıcı olacak.
- Türkçe ve İngilizce sürümler kelimesi kelimesine çevrilmeyecek; hedef kitleye uyarlanacak.
- Görseller anlatılan konuyla uyumlu olacak.
- Altyazılar okunabilir ve sesle senkron olacak.

### 4. Kaynak sistemi
Her senaryoda kaynak bağlantıları ve ilgili iddialar eşleştirilecek.
Gerçekler, iddialar, teoriler ve bilinmeyenler birbirinden ayrılacak.
Kaynağı doğrulanamayan bilgiler kesin gerçek gibi anlatılmayacak.
Bağlantının açılması tek başına doğrulama sayılmayacak.
İnsan editör kaynak onayı olmadan senaryo yayın aşamasına geçmeyecek.

### 5. Seslendirme
Türkçe ve İngilizce seslendirmeler doğal olmalı.
Telaffuz, vurgu, tempo, ses seviyesi ve gürültü kontrol edilmeli.
Ücretsiz seslendirme araçları öncelikli değerlendirilecek.

### 6. Görsel planı
Her sahne için görsel açıklaması, ekran yazısı, ses efekti, geçiş, tahmini süre, gerçek görsel kaynağı ve lisans bilgisi belirlenecek.

### 7. Yayın kontrolü
- Bilgi doğruluğu ve iddia-kaynak eşleşmesi
- İnsan editör kaynak onayı
- Telif ve lisans kontrolü
- Ses kalitesi
- Altyazı yazımı ve senkronu
- Görsel uyumu
- Türkçe/İngilizce dil kalitesi
- Proje sahibinin nihai onayı

### 8. Üretim paketi oluşturma
Kaynakları insan editör tarafından onaylanmış bir konu için bilingual production brief doldurulur. Örnek şablon: production_brief.example.json. Şablondaki pending değerler gerçek bir içerik için onay anlamına gelmez.

Komut:
python 05_VIDEO_SCRIPTS/build_production_pack.py --input path/to/approved_brief.json

Araç, Türkçe ve İngilizce senaryo dosyalarını, sahne planı CSV'sini, onaylı kaynak listesini ve kalite kontrol listesini üretir. Kaynak incelemesi onaylanmamışsa veya sahne/lisans bilgileri eksikse paketi üretmeyi reddeder. Bu araç seslendirme, altyazı senkronu veya video render işlemi yapmaz; bunlar sonraki üretim aşamalarıdır.

Yayın öncesi proje sahibi onayı zorunludur. Otomatik yayınlama yapılmayacak.
