# THE UNKNOWN FILES — Teknik Denetim
Tarih: 2026-11-30

## 1. Son tamamlanmış otomasyon

[Run #41](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46336349090) başarıyla tamamlandı: 17/17 adım başarılı, 116 test geçti.

- 18 konu keşfedildi ve editör incelemesine aktarıldı.
- 87 kaynak kaydı üretildi.
- 14 konuda en az bir erişilebilir kaynak adayı bulundu.
- 2 konu manuel erişim kontrolü gerektiriyor.
- 2 konuda bağımsız kaynak adayı bulunamadı.

Erişilebilir bağlantı, kaynak güvenilirliği veya iddianın doğrulanması demek değildir. Kaynakların doğrudan iddiayı desteklemesi ve birbirinden bağımsızlığı insan editör tarafından kontrol edilmelidir. Henüz onaylanmış kaynak veya kesinleşmiş konu yoktur.

## 2. Sonraki otomasyon denemesi

[Run #42](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46337334453) son kontrolde source verification adımında uzun süre çalışır durumda kaldı. Önceki adımlar ve 116 test başarılıydı; bu çalıştırmanın son adımları tamamlanmış olarak doğrulanamadı.

Bunu önlemek için workflow'a:
- Kaynak arama önbelleğini sonraki çalıştırmalarda geri yükleme,
- Kaynak doğrulama adımına 20 dakikalık süre sınırı
eklendi.

En yeni workflow commit'i: `6804dec8e5bd9c4104ccddd3572facf88576798e`.
[Run #50](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46337933591) bu commit ile kuyruğa alındı.

## 3. Bağımsız model değerlendirme sistemi eklendi

Aşağıdaki dosyalar GitHub'a eklendi:

- `topic_selection/prepare_evaluation.py`: aynı konu/kaynak paketinden ChatGPT ve Claude için ayrı promptlar ve ortak JSON veri paketi üretir.
- `topic_selection/test_prepare_evaluation.py`: paket üretim, kriter, ID ve RSS keşif kaydı testleri.
- `topic_selection/compare_evaluations.py`: iki modelin JSON çıktısını doğrular; eksik/tekrarlı konu, kriter, puan ve kaynak veto kontrolleri yapar.
- `topic_selection/test_compare_evaluations.py`: karşılaştırma ve veto güvenlik testleri.
- `docs/MODEL_EVALUATION_GUIDE.md`: modelleri ayrı çalıştırma ve sonuçları karşılaştırma talimatı.

Karşılaştırma aracı:
- Her iki modelden tüm konu ID'leri için değerlendirme ister.
- 1–5 aralığı ve bütün kriter anahtarlarını doğrular.
- Bağımsız kaynak sayısı sıfırsa veto zorunlu tutar.
- Modellerden biri veto verirse konuyu engelli olarak işaretler.
- Nihai sıralama ve ilk üç seçimini her koşulda kapalı tutar.

Claude henüz çalıştırılmadı. Bu araçlar Claude değerlendirmesinin yapıldığı anlamına gelmez; Claude'un gerçek çıktısı ayrıca alınmalıdır.

## 4. Puanlama kriteri uyumsuzluğu

Mevcut `topic_selection/scoring_criteria.json` dokuz kriter kullanıyor. Daha önce kabul edilen proje çerçevesi ise yedi kriterdi:
- Kaynak doğrulanabilirliği %25
- Merak / hook %20
- Shorts uyumu %15
- Görsel potansiyel %15
- Özgünlük %10
- Türkçe/İngilizce uyumu %10
- Risk %5 (ters puan)

Mevcut dosya bu yapıyla aynı değil. Ağırlıklar ve kriterler kullanıcı onayı olmadan değiştirilmedi. Model paketleri bu nedenle `needs_owner_alignment` durumuyla üretilir; ağırlıklı sıralama ve ilk üç seçimi yasaktır.

## 5. İçerik üretimi ve kalite

Mevcut otomasyon araştırma, keşif, kaynak adayı bulma ve editör incelemesine hazırlık yapıyor. Senaryo, ses, altyazı, görsel, telif ve nihai video kalite kontrolü ile yayın sonrası izlenme süresi, ilk 30 saniye tutma, CTR ve abone dönüşümü henüz otomatik üretim/analiz hattına bağlanmadı.

## 6. Sonraki teknik sıra

1. Run #50'nin tamamlanmasını ve yeni testleri doğrula.
2. Run artifact'inde model değerlendirme paketinin gerçekten üretildiğini kontrol et.
3. ChatGPT ve Claude değerlendirmelerini ayrı ayrı al; model kimliklerini ve JSON çıktılarının bütünlüğünü doğrula.
4. Karşılaştırma aracını iki gerçek model çıktısıyla test et.
5. Onaylı puanlama kriterlerini proje sahibiyle hizala; onay olmadan ağırlık değiştirme.
6. İnsan editör kaynak kontrollerini tamamlasın; veto ve belirsizlikleri çözsün.
7. Ancak bunlardan sonra üç aday için proje sahibinin nihai onayını al.

**Yayın güvenliği:** Proje sahibinin açık onayı olmadan hiçbir içerik yayımlanmaz.
