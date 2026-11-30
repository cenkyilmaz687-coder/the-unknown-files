# THE UNKNOWN FILES — Teknik Denetim
Tarih: 2026-11-30

## 1. Önceki hata ve düzeltme zinciri

- [Run #38](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46334691148) ve [Run #39](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46334724213) test paketini ve kaynak aktarım adımlarını geçti; editör karar dry-run adımında başarısız oldu.
- Hata nedeni: karar şablonu `07_AUTOMATION/data/review_reports/review_decisions.txt` konumuna üretilirken uygulama `topic_selection/data/review_decisions.txt` konumunu okuyordu.
- `topic_selection/apply_review_decisions.py` içindeki varsayılan karar yolu rapor dizinine taşındı. Düzeltme commit'i: `ac801dfd2ef90f1109f46de9e93598aa8e2131ee`.
- [Run #40](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46335093686), [Run #41](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46336349090) ve [Run #42](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46337334453) başarılı tamamlandı.
- Kaynak doğrulama süresini sınırlamak ve sonraki çalıştırmalarda arama önbelleğini kullanmak için workflow'a 20 dakikalık kaynak doğrulama sınırı ve cache adımı eklendi.

## 2. Güncel doğrulanmış otomasyon

[Run #52](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46337975316) — **başarılı**.

- 125/125 test geçti.
- Workflow'un 20/20 adımı başarılı tamamlandı.
- Kaynak doğrulama, konu aktarımı, insan editör raporu, karar dry-run, bağımsız model paketleri, araştırma raporu ve artifact yüklemesi başarılı.
- Artifact: `the-unknown-files-research`, 95,711 bayt, 14 gün saklama.
- Artifact bağlantısı: [Run #52 artifact](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/46337975316/artifacts/15340553547).

## 3. Bu çalıştırmanın araştırma ve editör inceleme özeti

- 18 konu editör incelemesine aktarıldı.
- 116 kaynak kaydı var: 98 bağımsız kaynak adayı kaydı ve 18 RSS keşif kaydı.
- 87 bağlantı erişilebilir, 28 bağlantı başarısız, 1 bağlantı kontrol edilmemiş.
- 17 konuda en az bir bağımsız kaynak adayı kaydı var; 1 konu yalnızca RSS keşif kaydı içeriyor.
- 116 kaynağın tamamı `pending`; editör adı/kararı girilmemiş ve karar şablonundaki tüm satırlar `bekle` durumunda.

**Kritik ayrım:** `independent_candidate` doğrulanmış veya editörce bağımsız bulunmuş kaynak demek değildir; yalnızca inceleme adayıdır. Bağlantının açılması iddiayı doğrulamaz. RSS kaydı kanıt değildir. Yayıncı güvenilirliği, kaynakların birbirinden bağımsızlığı ve temel iddiayı doğrudan desteklemeleri insan editör tarafından kontrol edilmelidir. Hiçbir kaynak onaylanmış veya konu kesinleşmiş sayılmamıştır.

## 4. ChatGPT ve Claude bağımsız değerlendirme paketleri

Run #52 artifact'inde aşağıdaki üç dosya üretildi:

- `topic_selection/data/model_evaluations/evaluation_package.json`
- `topic_selection/data/model_evaluations/CHATGPT_EVALUATION_PROMPT.md`
- `topic_selection/data/model_evaluations/CLAUDE_EVALUATION_PROMPT.md`

Ortak paket aynı 18 konu ve 116 kaynak kaydını iki modele de verir; model talimatları ayrı tutulur. İki gerçek model değerlendirmesi henüz çalıştırılmış değildir. Çıktılar daha sonra `chatgpt_evaluation.json` ve `claude_evaluation.json` olarak ayrı saklanmalı ve `compare_evaluations.py` ile doğrulanmalıdır.

## 5. Puanlama kriteri uyumsuzluğu — sıralama kilidi

Depodaki `scoring_criteria.json` dokuz kriter kullanıyor. Önceden konuşulan çerçeve ise yedi kriterdi: kaynak doğrulanabilirliği %25, hook %20, Shorts uyumu %15, görsel potansiyel %15, özgünlük %10, çift dil uyumu %10 ve risk %5 (ters puan).

Bu iki rubrik aynı değildir. Ağırlıklar kullanıcı onayı olmadan değiştirilmedi. Model paketleri `needs_owner_alignment` durumunda üretildi; ağırlıklı sıralama ve nihai ilk üç seçimi kapalıdır. Modellerin görüşleri kaynak onayı veya editör kararı değildir.

## 6. Sonraki işlem sırası

1. Aynı `evaluation_package.json` dosyasını ve yalnızca kendisine ait promptu ayrı ChatGPT ve Claude oturumlarına ver.
2. İki modelin JSON çıktılarını birbirinden ayrı sakla.
3. İki çıktıyı karşılaştırma aracıyla doğrula; veto ve kriter uyuşmazlıklarını incele.
4. Rubrik uyumsuzluğunu kullanıcı kararıyla çöz; onay gelmeden puan ağırlıklarını değiştirme.
5. İnsan editör kaynak kontrollerini ve karar kayıtlarını tamamlasın.
6. Nihai üç konu için son kararı kullanıcı versin.

**Yayın güvenliği:** İnsan editör onayı ve kullanıcının açık nihai onayı olmadan hiçbir konu kesinleştirilmez ve hiçbir içerik yayımlanmaz.
