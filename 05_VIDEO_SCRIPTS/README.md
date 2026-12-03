# THE UNKNOWN FILES
## VIDEO SCRIPT AND RENDER SYSTEM

### 1. Amaç
Bütün videoların aynı profesyonel araştırma ve anlatım standartlarında hazırlanması.

### 2. Shorts standartları
- Hedef süre 45–60 saniye.
- İlk 2 saniyede güçlü merak unsuru.
- Gereksiz giriş kullanılmayacak.
- Türkçe ve İngilizce sürümler kelimesi kelimesine çevrilmeyecek; hedef kitleye uyarlanacak.
- Altyazılar okunabilir ve sesle senkron olacak.

### 3. Kaynak ve senaryo sistemi
Her önemli iddia onaylı kaynakla eşleştirilecek. Gerçekler, iddialar, teoriler ve bilinmeyenler birbirinden ayrılacak. Bağlantının açılması tek başına doğrulama sayılmayacak. İnsan editör kaynak onayı olmadan üretim paketi oluşturulmayacak.

Üretim brief şablonu: production_brief.example.json

Komut:
python 05_VIDEO_SCRIPTS/build_production_pack.py --input path/to/approved_brief.json

Araç Türkçe ve İngilizce senaryoları, sahne planı CSV'sini, onaylı kaynak listesini ve kalite kontrol listesini oluşturur. Kaynak onayı yoksa, RSS kaydı kanıt olarak sunulursa veya lisans bilgisi eksikse işlemi durdurur.

### 4. FFmpeg ile dikey video üretimi
Render manifest şablonu: render_manifest.example.json

Gerekli yerel araçlar: FFmpeg ve FFprobe.

Önizleme komutu:
python 05_VIDEO_SCRIPTS/render_short.py --manifest path/to/render_manifest.json --out rendered_videos --preview

Nihai render için manifest içinde source_review_status=approved, owner_topic_approval=true, owner_video_approval=true olmalı; ayrıca onaylı kaynak dosyası, iki dilde ses, iki SRT altyazısı ve her sesin ticari kullanım lisans kaydı bulunmalı. Önizleme modu yalnızca video onayını atlar; konu ve kaynak onayını atlamaz.

Render çıktısı:
- 1080×1920 dikey video
- 30 FPS
- H.264 High Profile, Level 4.1, veryfast encoder preset
- AAC ses
- SRT altyazı videoya işlenmiş
- Türkçe ve İngilizce ayrı MP4

Araç kaynak klasörünün dışındaki dosya yollarını reddeder. Sahne toplamı 45–60 saniye olmalı ve ses süresiyle 0,75 saniye tolerans içinde eşleşmelidir. Video oluşturulur; YouTube'a yükleme veya yayınlama yapılmaz.

### 5. Claude sonrası üretim hazırlığı

`topic_selection/prepare_production_queue.py` ortak ilk üç seçiminden sonra her konu için `RESEARCH_AND_SCRIPT_PROMPT.md`, `SOURCE_REVIEW_REQUIRED.json` ve `VIDEO_ASSET_PLAN.md` üretir. Bu dosyalar kaynak incelemesi ve senaryo hazırlığı için hazır paketlerdir; insan kaynak onayı, konu onayı ve video onayı yerine geçmez. Senaryolar yalnızca onaylı kaynaklara dayanarak tamamlanır.

### 6. Ses ve lisans güvenliği
Her iki dilde ses dosyası için sağlayıcı ve ticari kullanım lisansı kaydedilmelidir. TTS motorunun lisansı ile ses modelinin lisansı aynı olmayabilir. Her ses modelinin lisansı ayrıca doğrulanmadan monetizasyon amaçlı kullanılmayacaktır.

### 7. Yayın kontrolü
- Bilgi doğruluğu ve iddia-kaynak eşleşmesi
- İnsan editör kaynak onayı
- Telif ve lisans kontrolü
- Ses kalitesi ve telaffuz
- Altyazı yazımı ve senkronu
- Görsel uyumu
- Türkçe/İngilizce dil kalitesi
- Proje sahibinin nihai video onayı

Yayın yüklemesi kullanıcı tarafından manuel yapılır. Otomatik yayınlama yoktur.
