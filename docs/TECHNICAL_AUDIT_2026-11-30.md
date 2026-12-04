# THE UNKNOWN FILES — Teknik Denetim (Tarihsel Kayıt)
Tarih: 30 Kasım 2026

> **Tarihsel durum notu:** Bu denetim 30 Kasım 2026 tarihindeki durumu kaydeder; sonraki geliştirmelerden önceki bir anlık görüntüdür. Güncel uygulama kuralları ve test durumu için kök README.md, 05_VIDEO_SCRIPTS/PIPELINE_STATUS.md ve topic_selection/AUTOMATION_STATUS.md dosyalarını esas alın. Bu kayıttaki zorunlu insan kaynak/konu onayı, eski ses altyapısı ve eski CI durumu artık geçerli değildir.

## Son doğrulanmış otomasyon
[Run #80](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46368640187) başarılı: **160/160 test geçti**, FFmpeg entegrasyon testi atlanmadan çalıştı ve iki dil için dikey video çıktıları doğrulandı. Workflow'un 16 ana adımı da başarılı tamamlandı.

## Puanlama standardı
Onaylı yedi kriter: kaynak doğrulanabilirliği %25, merak ve ilk kanca %20, Shorts uyumu %15, görsel potansiyel %15, özgünlük %10, çift dil uyumu %10, risk %5. Shorts hedefi 45–60 saniyedir. Uygunluk eşiği 3,5 (dahil). Kaynak vetosu puandan bağımsızdır. Model karşılaştırması otomatik ilk üçü seçmez.

## Araştırma verisi
Son başarılı araştırma paketinde 18 konu ve 109 kaynak kaydı bulunuyor: 91 bağımsız kaynak adayı, 18 RSS keşif kaydı. Bağlantı durumu 81 erişilebilir, 27 başarısız, 1 kontrol edilmemiş. Bağımsız aday kaydı editör onayı değildir; iddianın doğrudan desteklenmesi ve yayıncı bağımsızlığı insan tarafından kontrol edilmelidir.

## İki model değerlendirme paketi
Aynı 18 konu ve kaynak kayıtlarını içeren evaluation_package.json ile ayrı ChatGPT ve Claude prompt dosyaları üretildi. Güncel ayrı indirme paketi hazırlandı: the-unknown-files-independent-evaluation.zip (Run #80). ChatGPT ve Claude'un gerçek değerlendirmeleri henüz alınmadı. Claude oturumunda ayrıca çalıştırılmalı.

## Üretim altyapısı
- build_production_pack.py: editör onaylı kaynakları, Türkçe/İngilizce senaryoları, sahne planını, kaynak listesini ve QC kontrolünü paketler.
- render_short.py: FFmpeg ile 45–60 saniyelik, 1080×1920, 30 FPS, H.264 High Profile Level 4.1, AAC Türkçe ve İngilizce videolar üretir; SRT altyazıyı videoya işler.
- Render; konu onayı, editör kaynak onayı, kaynak kayıt dosyası, lisanslı görseller, iki dilde ses ve SRT ister. Final render için video onayı da zorunludur. Önizleme yalnızca video onayı adımını atlar.
- Gerçek FFmpeg entegrasyon testi hem yerelde hem GitHub Actions'ta geçti. İki adet 50 saniyelik dikey MP4 üretildi; 1080×1920, H.264 High Level 4.1, AAC ve 30 FPS doğrulandı.
- Render aracı seslendirme üretmez; ses dosyaları ve SRT altyazılar önceden hazırlanmalıdır. Otomatik YouTube yükleme yapılmaz.

## Analitik
analyze_performance.py YouTube Studio CSV'sinden 24 saat/7 gün/28 gün görüntülenme, CTR, Shorts izlemeyi seçme/kaydırma, ilk 30 saniye tutma, ortalama izlenme, abone dönüşümü ve etkileşim raporu üretir. Canlı kanal bağlantısı henüz yoktur. Eksik veri sıfır olarak gösterilmez; Shorts ortalama izlenme yüzdesi %100'ü aşabilir.

## Lisans ve araç seçimi
Shotcut ücretsiz/açık kaynak masaüstü düzenleyici adayıdır. Whisper MIT lisanslı çok dilli konuşma tanıma adayıdır. Piper TTS'de motor lisansı ile her ses modelinin lisansı ayrıdır; ticari izin model kartı ve eğitim zincirinden doğrulanmadan kullanılmayacaktır.

## Depo gizliliği
GitHub deposu hâlâ public görünüyor. Bağlı GitHub işlemleri görünürlük değiştiremiyor. Depo sahibi Settings → General → Danger Zone → Change repository visibility → Make private adımlarını uygulamalı. Tamamlanana kadar gizli bilgi veya erişim anahtarı eklenmemeli.

## Kalan işler
1. Depoyu private yap.
2. ChatGPT ve Claude değerlendirmelerini ayrı çalıştırıp karşılaştır.
3. İnsan editör kaynak onaylarını ve proje sahibinin konu onayını tamamla.
4. Ticari lisansı doğrulanmış Türkçe/İngilizce sesleri seç ve seslendirmeleri üret.
5. Altyazı SRT'lerini üretip senkron kontrolü yap.
6. Gerçek lisanslı görsellerle ilk Türkçe ve İngilizce Shorts çiftini render et.
7. Yayın öncesi kalite kontrolü ve proje sahibi video onayı.
8. YouTube Studio CSV verisi veya canlı analitik entegrasyonuyla performans takibi.

İnsan editör ve proje sahibi onayı olmadan konu kesinleştirilmez ve video yayımlanmaz. Yükleme manuel kalır.
