# THE UNKNOWN FILES — Teknik Denetim
Tarih: 2026-11-30

## 1. Son doğrulanmış otomasyon

[Run #72](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46367123191) — **başarılı**.

- 146/146 otomatik test geçti.
- Workflow'un 16 ana adımının tamamı başarılı.
- Kaynak doğrulama, konu aktarımı, insan editör raporu, karar dry-run, model değerlendirme paketi, araştırma raporu ve artifact yüklemesi başarılı.
- Artifact: the-unknown-files-research, 90,118 bayt.

## 2. Puanlama standardı — UYUMLANDI

Onaylanmış yedi kriter:
| Kriter | Ağırlık |
|---|---:|
| Kaynak doğrulanabilirliği | %25 |
| Merak ve ilk kanca | %20 |
| Shorts uyumu (45–60 saniye) | %15 |
| Görsel potansiyel | %15 |
| Özgünlük | %10 |
| Çift dil uyumu | %10 |
| Risk (ters puan) | %5 |

Puan aralığı 1–5, uygunluk eşiği 3,5 (dahil). Kaynak vetosu puandan bağımsızdır. En fazla 10 aday kısa listeye alınır; liste zayıf adaylarla doldurulmaz. Model karşılaştırıcısı otomatik ilk üç seçmez.

## 3. Araştırma paketi

Run #72 artifact'indeki güncel veri:
- 18 konu.
- 109 kaynak kaydı.
- 91 bağımsız kaynak adayı (henüz editörce doğrulanmış değil).
- 18 RSS keşif kaydı (kanıt değil).
- 81 bağlantı erişilebilir, 27 başarısız, 1 kontrol edilmemiş.
- 17 konuda en az bir bağımsız kaynak adayı kaydı; 1 konu yalnızca RSS kaydı içeriyor.

Bağlantının açılması iddiayı doğrulamaz. independent_candidate yalnızca inceleme adayıdır. Yayıncı güvenilirliği, bağımsızlık ve temel iddiayı doğrudan destekleme durumu insan editör tarafından kontrol edilmelidir. Hiçbir konu onaylanmış sayılmaz.

## 4. İki model değerlendirme paketi

Run #72 artifact'inde aynı 18 konu ve 109 kaynak kaydı için:
- evaluation_package.json
- CHATGPT_EVALUATION_PROMPT.md
- CLAUDE_EVALUATION_PROMPT.md

Ayrıca bunları içeren ayrı dosya hazırlandı: the-unknown-files-independent-evaluation.zip. ZIP bütünlüğü kontrol edildi ve rubric aligned.

ChatGPT ve Claude'un gerçek bağımsız değerlendirmeleri henüz alınmadı. Claude oturumunda ayrı değerlendirme çalıştırılmalı; çalıştırılmamış bir model değerlendirmesi yapılmış gibi raporlanamaz.

## 5. Yeni üretim ve analiz araçları

### Bilingual üretim paketi
05_VIDEO_SCRIPTS/build_production_pack.py:
- İnsan editör kaynak onayı yoksa üretim paketini durdurur.
- En az bir bağımsız ve doğrudan iddiayı destekleyen editör onaylı kaynak ister.
- RSS keşif kaydını kanıt olarak kabul etmez; bozuk kaynak kayıtlarını reddeder.
- Konu kimliğini güvenli klasör adı olarak doğrular.
- Türkçe ve İngilizce senaryo dosyaları, sahne planı CSV'si, onaylı kaynak listesi ve kalite kontrol listesi üretir.
- 45–60 saniyelik, kesintisiz sahne zaman çizelgesi ve lisans bilgisi ister.
- Proje sahibinin nihai onayı olmadan release durumunu owner_approval_pending tutar.

Bu araç henüz seslendirme üretmez, altyazıyı senkronize etmez ve video render etmez.

### YouTube performans raporu
08_ANALYTICS/analyze_performance.py:
- 24 saat / 7 gün / 28 gün görüntülenme.
- Gösterim ve CTR.
- Shorts izlemeyi seçme / kaydırma.
- İlk 30 saniye tutma.
- Ortalama görüntüleme süresi ve izlenme yüzdesi.
- Abone dönüşümü ve etkileşim oranı.
- Türkiye ve Global kanallarını ayrı gruplar.

Eksik veri sıfır olarak gösterilmez. Shorts ortalama izlenme yüzdesi döngü nedeniyle %100'ü aşabilir. Araç şu anda YouTube hesabına doğrudan bağlanmaz; YouTube Studio CSV içe aktarma kullanır.

## 6. Ücretsiz üretim araçları — lisans kontrolü

- Shotcut ücretsiz ve açık kaynaklıdır; SRT, VTT, ASS ve SSA altyazı formatlarını içe aktarabilir. Video montajı için ilk masaüstü adayıdır.
- Whisper açık kaynak MIT lisanslıdır ve çok dilli ses tanıma sağlar; Türkçe sesin İngilizce altyazı taslağına dönüştürülmesi için değerlendirilebilir.
- Piper yerel TTS motorudur; ancak motor lisansı ile her ses modelinin lisansı farklıdır. Türkçe ve İngilizce ses modelleri için model kartı ve tüm eğitim zinciri ticari kullanıma izin vermeden kanal üretiminde kullanılmayacak.

Üretim araçlarının son seçimi, gerçek ses kalitesi ve ticari lisans kontrolü tamamlandıktan sonra yapılacaktır.

## 7. Depo gizliliği — MANUEL İŞLEM GEREKLİ

GitHub API kontrolünde depo görünürlüğü public. Önceki proje hedefi private depo idi. Mevcut GitHub bağlantısı görünürlük değiştirme yetkisi sunmuyor.

Depo sahibi GitHub'da Settings → General → Danger Zone → Change repository visibility → Make private yolunu kullanmalı. Tamamlanana kadar gizli bilgi, erişim anahtarı veya kişisel veri depoya eklenmemeli.

## 8. Kalan işler

1. Depoyu private yap.
2. Değerlendirme paketini ChatGPT ve Claude'da ayrı çalıştırıp iki JSON çıktısını karşılaştır.
3. İnsan editör kaynak incelemesini ve konu onaylarını tamamla.
4. Senaryo üretiminden sonra Türkçe/İngilizce seslendirme, altyazı, görsel üretim, montaj ve yayın öncesi kalite kontrol hattını kur.
5. İlk Türkçe ve İngilizce Shorts çiftini üretip uçtan uca dene.
6. YouTube Studio CSV verileriyle ilk performans raporunu oluştur; canlı analitik entegrasyonunu daha sonra bağla.
7. İlk üç konu ve yayın için proje sahibinin nihai onayını al.

Yayın yüklemesi manuel kalacak. İnsan editör ve proje sahibi onayı olmadan konu kesinleştirilmez, içerik yayımlanmaz.
