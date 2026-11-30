# THE UNKNOWN FILES — Teknik Denetim
Tarih: 2026-11-30

## 1. Son doğrulanmış otomasyon

[Run #58](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46365026200) — **başarılı**.

- 126/126 otomatik test geçti.
- Workflow'un 16 ana adımının tamamı başarılı.
- Kaynak doğrulama, konu aktarımı, insan editör raporu, karar dry-run, model paketleri, araştırma raporu ve artifact yüklemesi başarılı.
- Artifact: the-unknown-files-research, 90,145 bayt.
- [Run #58 sonuçları](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46365026200).

## 2. Puanlama standardı — UYUMLANDI

topic_selection/scoring_criteria.json, kanal standartlarında onaylanmış yedi kriterle aynı hâle getirildi:

| Kriter | Ağırlık |
|---|---:|
| Kaynak doğrulanabilirliği | %25 |
| Merak ve ilk kanca | %20 |
| Shorts uyumu (45–60 saniye) | %15 |
| Görsel potansiyel | %15 |
| Özgünlük | %10 |
| Çift dil uyumu | %10 |
| Risk (ters puan) | %5 |

- Puan aralığı 1–5.
- Ağırlıklı uygunluk eşiği 3,5 (dahil).
- En az bir güvenilir, bağımsız ve temel iddiayı doğrudan destekleyen kaynak zorunlu; kaynak vetosu puandan bağımsızdır.
- En fazla 10 uygun aday kısa listeye alınır; eksik sayı zayıf adaylarla doldurulmaz.
- Model karşılaştırması artık aligned durumunu kullanır. Yine de model karşılaştırıcısı otomatik olarak ilk üçü seçmez; insan kaynak incelemesi ve proje sahibinin nihai kararı zorunludur.

Güncellenen dosyalar: scoring_criteria.json, prepare_evaluation.py, compare_evaluations.py, ilgili test dosyaları ve MODEL_EVALUATION_GUIDE.md.

## 3. Güncel araştırma arşivi

Run #58 artifact'indeki araştırma paketi:

- 18 konu.
- 109 kaynak kaydı.
- 91 bağımsız kaynak adayı (henüz editörce doğrulanmış değildir).
- 18 RSS keşif kaydı (kanıt değildir).
- 81 bağlantı erişilebilir, 27 bağlantı başarısız, 1 bağlantı kontrol edilmemiş.
- 18 konudan 17'sinde en az bir bağımsız kaynak adayı kaydı var; 1 konu yalnızca RSS keşif kaydı içeriyor.

**Kritik ayrım:** independent_candidate doğrulanmış kaynak demek değildir; yalnızca editör inceleme adayıdır. Bağlantının açılması iddiayı doğrulamaz. Yayıncı güvenilirliği, kaynak bağımsızlığı ve temel iddiayı doğrudan destekleme durumu insan editör tarafından kontrol edilmelidir. Hiçbir konu otomatik olarak onaylanmış sayılmaz.

## 4. İki model için değerlendirme paketi

Run #58 artifact'inde evaluation_package.json, CHATGPT_EVALUATION_PROMPT.md ve CLAUDE_EVALUATION_PROMPT.md dosyaları bulunuyor.

Dosyalar aynı 18 konu ve 109 kaynak kaydını iki modele de verir. Paket doğrulandı; ZIP bütünlüğü sağlam ve rubric aligned.

Ayrıca üç dosya ve kısa kullanım talimatını içeren ayrı paket hazırlandı: the-unknown-files-independent-evaluation.zip.

ChatGPT ve Claude'un gerçek bağımsız değerlendirmeleri henüz alınmadı. Claude hesabı/oturumu üzerinden manuel değerlendirme gerekiyor; Claude çalıştırılmış gibi raporlanamaz.

## 5. Üretim hattında kalan işler

Araştırma ve editör karar altyapısı mevcut; fakat uçtan uca video üretim hattı henüz tamamlanmadı:

1. Senaryo üretimi ve iddia-kaynak eşleştirmesi.
2. Türkçe ve İngilizce kültürel uyarlama.
3. İki dilde seslendirme ve telaffuz kontrolü.
4. Altyazı üretimi ve senkron kontrolü.
5. Görsel/harita/sahne planı ve lisans kayıtları.
6. Video montajı ve teknik kalite kontrolü.
7. YouTube Studio verileriyle performans raporlama.

Yayın yüklemesi manuel kalacak. Proje sahibinin açık onayı olmadan otomatik yayınlama yapılmayacak.

## 6. Depo gizliliği — MANUEL İŞLEM GEREKLİ

GitHub API kontrolünde depo görünürlüğü public olarak görünüyor. Projenin önceki gizlilik hedefiyle çelişiyor. Mevcut bağlı GitHub işlemleri depo görünürlüğünü değiştirme yetkisi sunmuyor.

GitHub'da depo sahibi hesabıyla:
Settings → General → Danger Zone → Change repository visibility → Make private
adımları uygulanmalı. Bu işlem tamamlanana kadar depoya gizli bilgi, erişim anahtarı veya kişisel veri eklenmemeli.

## 7. Kalan işlem sırası

1. Depoyu private yap.
2. Değerlendirme paketini ChatGPT ve Claude'da ayrı ayrı çalıştır.
3. İki JSON çıktısını karşılaştırma aracından geçir.
4. İnsan editör kaynak incelemelerini tamamla.
5. Senaryo, ses, altyazı, görsel ve montaj hattını kurup uçtan uca test et.
6. İlk üç konu için proje sahibinin nihai onayını al.
7. İlk Türkçe ve İngilizce Shorts çiftini üret; yayın öncesi kalite kontrolünden geçir.
8. Yayın sonrası performans ölçümünü başlat.

**Yayın güvenliği:** Model görüşleri editör onayı değildir. Kaynak onayı ve proje sahibinin açık onayı olmadan konu kesinleştirilmez ve video yayımlanmaz.
