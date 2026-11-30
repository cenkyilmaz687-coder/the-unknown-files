# THE UNKNOWN FILES — Teknik Denetim
Tarih: 2026-11-30
Workflow: [Run #41](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46336349090)
Commit: `d38e2ce3a1614a3abaf20ee4357c6d574118c002`

## 1. Otomasyon durumu

Run #41 başarıyla tamamlandı. Workflow içindeki 17 adımın tamamı başarılıdır. Test sonucu: **116 passed in 0.28s**.

Araştırma çıktısı:
- Keşfedilen konu: 18
- Kaynak kayıtları: 87
- En az bir erişilebilir kaynak adayı bulunan konu: 14
- Manuel erişim kontrolü gereken konu: 2
- Bağımsız kaynak adayı bulunamayan konu: 2

Bu sayılar kaynakların güvenilir veya iddiayı doğruladığı anlamına gelmez. Kaynakların sahipliği, sendikasyon ilişkisi ve temel iddiayı doğrudan destekleyip desteklemediği editör tarafından incelenmelidir.

## 2. Editör inceleme durumu

Workflow, 18 konu için kaynak inceleme raporu ve karar şablonu oluşturdu. Şablondaki bütün kaynak kararları `bekle` durumundadır. Henüz editör tarafından onaylanmış kaynak yoktur. Bu nedenle kaynak vetosunu geçmiş konu veya yayınlanabilir konu ilan edilmemiştir.

Araştırma arşivi: [Run #41 artifact](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46336349090/artifacts/15340232136)

## 3. Puanlama kriteri uyumsuzluğu — seçimden önce çözülmeli

Projenin daha önce onaylanan puanlama çerçevesi:
- Kaynak doğrulanabilirliği: %25
- Merak / hook: %20
- Shorts uyumu (45–60 saniye): %15
- Görsel potansiyel: %15
- Özgünlük: %10
- Türkçe/İngilizce uyumu: %10
- Risk: %5 (ters puan)

Mevcut `topic_selection/scoring_criteria.json` ise 9 kriter kullanıyor: kaynak, hook, hikâye anlatımı, evergreen, izleyici talebi/rakip, görselleştirilebilirlik, özgünlük, iki dil uyumu ve risk. Shorts uygunluğu ayrı değerlendirme olarak tutulmuş; ağırlık dağılımı da önceki onaylı 7 kriterle aynı değil.

Bu fark sessizce düzeltilmemeli veya yeni ağırlıklar onaysız kabul edilmemelidir. Mevcut kriter dosyası değiştirilmeden önce puanlama çerçevesi eski onaylı sürüme göre hizalanmalıdır. Bu nedenle bu denetimde konu puanlaması ve ilk üç seçimi yapılmadı.

## 4. Model değerlendirme entegrasyonu

Repo içinde `topic_selection/topic_schema.py` ve kaynak inceleme araçları mevcut. Ancak `topic_selection` dizininde bağımsız ChatGPT/Claude değerlendirme paketlerini üreten ve iki modelin sonuçlarını karşılaştıran `prepare_evaluation.py` / `select_common_topics.py` dosyaları bulunmuyor.

Claude değerlendirmesi bu workflow'da çalıştırılmadı. ChatGPT ve Claude'un bağımsız değerlendirme yaptığı iddia edilemez. Claude çıktısı manuel olarak sağlanana kadar karşılaştırma tamamlanmış sayılmaz.

## 5. İçerik üretimi ve kalite

Bu workflow araştırma, keşif, kaynak adayı bulma ve editör inceleme hazırlığı yapıyor. Senaryo, ses, altyazı, görsel, telif ve nihai video kalite kontrolünü; yayın sonrası izlenme süresi, ilk 30 saniye tutma, CTR ve abone dönüşümünü henüz otomatik yürütmüyor. Bunlar ayrı üretim ve analiz aşamalarıdır.

## 6. Sonraki teknik sıra

1. Onaylı puanlama kriterlerini mevcut JSON ile hizala; ağırlıkları kullanıcı onayı olmadan değiştirme.
2. Araştırma arşivinden ChatGPT ve Claude için aynı konu/kaynak verisini içeren ayrı değerlendirme paketleri üret.
3. Her modelin değerlendirme JSON'unu şemaya göre doğrula.
4. İki modelin puanlarını, sıralamalarını ve görüş ayrılıklarını karşılaştır.
5. Kaynak vetosu ve editör onayı tamamlanmadan ilk üçü kesinleştirme.
6. Kullanıcının nihai onayından sonra senaryo ve üretim hattına geç.

**Yayın güvenliği:** Kullanıcının açık onayı olmadan hiçbir içerik yayımlanmaz.
