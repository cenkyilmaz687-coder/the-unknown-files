# THE UNKNOWN FILES — Claude Sonrası Çalıştırma Rehberi

Bu rehber, Claude değerlendirmesi gelmeden önce teknik akışın hazır tutulması için yazılmıştır. Claude değerlendirmesi uydurulmaz veya otomatik üretilmez.

## 1. Claude dosyasını kaydetme

Claude'dan dönen JSON'u şu dosya adıyla kaydet:

`topic_selection/manual_evaluations/claude_evaluation.json`

Dosyada şu alanlar bulunmalı:
- `model`: `claude`
- `package_version`: `1.0`
- `rubric_status`: `aligned`
- `package_hash`: paylaşılan `evaluation_package.json` içindeki hash ile birebir aynı
- Paketteki her konu için tam bir değerlendirme
- Her değerlendirmede yedi puanlama kriteri
- `preferred_top_three`: uygunluk koşullarını geçen en fazla üç farklı konu kimliği

Claude yalnızca şu iki dosyayı kullanmalıdır:
- `evaluation_package.json`
- `CLAUDE_EVALUATION_PROMPT.md`

## 2. Otomatik doğrulama ve ortak seçim

Claude JSON'u `main` dalına eklendiğinde operasyon workflow'u otomatik tetiklenir.

Workflow şu kontrolleri yapar:
1. ChatGPT ve Claude dosyalarının aynı paket hash'ini taşıdığını doğrular.
2. Her iki modelin bütün konuları değerlendirdiğini kontrol eder.
3. Puan aralıklarını, kriterleri, kaynak vetolarını ve tercih listelerini doğrular.
4. Ortak tercihleri önce alır; kalan yerleri iki modelin ortalama ağırlıklı puanına göre doldurur.
5. Kaynak vetosu, bağımsız kaynak eksikliği, 3.5 altı puan, önemli puan anlaşmazlığı veya disputed/unverified durumunda konuyu dışarıda bırakır.
6. Üç uygun konu yoksa listeyi doldurmaz.

Beklenen çıktılar:
- `topic_selection/manual_evaluations/comparison/model_comparison.json`
- `topic_selection/manual_evaluations/comparison/common_selection.json`
- `topic_selection/manual_evaluations/comparison/common_selection.md`
- `topic_selection/manual_evaluations/production_queue/production_queue.json`
- Her seçilen konu klasöründe `RESEARCH_AND_SCRIPT_PROMPT.md`, `SOURCE_REVIEW_REQUIRED.json` ve `VIDEO_ASSET_PLAN.md`

## 3. İnsan kaynak incelemesi

Model değerlendirmeleri kaynak onayı değildir. Seçilen her konu için:
- Yayıncı güvenilirliği kontrol edilir.
- Kaynağın diğer kaynaklardan gerçekten bağımsız olup olmadığı kontrol edilir.
- Kaynak metninin senaryoda kullanılacak iddiayı doğrudan desteklediği kontrol edilir.
- Erişilebilir bağlantı tek başına kanıt kabul edilmez.
- RSS keşif kaydı kanıt kabul edilmez.
- En az bir güvenilir, bağımsız ve iddiayı doğrudan destekleyen kaynak insan editör tarafından onaylanır.
- Editör notu ve inceleme tarihi kaydedilir.

Kaynak incelemesi geçmeyen konu üretime alınmaz.

## 4. Senaryo ve üretim

Kaynak incelemesinden sonra her konu için:
1. Türkçe 45–60 saniyelik özgün anlatım hazırlanır.
2. İngilizce 45–60 saniyelik, global izleyiciye uyarlanmış anlatım hazırlanır.
3. Her iddia onaylı kaynağa eşleştirilir.
4. 6–8 sahnelik 9:16 storyboard ve özgün/lisanslı görsel planı hazırlanır.
5. Türkçe ve İngilizce ses dosyaları, SRT altyazıları ve ticari kullanım lisansları kaydedilir.
6. `05_VIDEO_SCRIPTS/build_production_pack.py` kaynak onayını kontrol eder.
7. Render manifesti tüm dosya, süre, lisans ve onay koşullarını doğrular.
8. Önizleme ve nihai video kontrolleri yapılır.

## 5. Yayın kapısı

Nihai render için üç ayrı koşul korunur:
- İnsan kaynak incelemesi onaylı.
- Proje sahibinin konu onayı verilmiş.
- Proje sahibinin son video onayı verilmiş.

Türkçe ve İngilizce MP4 ayrı üretilir. YouTube'a otomatik yükleme yapılmaz; son yükleme manuel olarak proje sahibi tarafından gerçekleştirilir.

## 6. Değiştirilmeyecek güvenlik kuralları

- Claude değerlendirmesi gelmeden ortak ilk üç seçilmiş gibi davranılmaz.
- Model puanları editör kaynak onayının yerine geçmez.
- Kaynak vetosu puanla aşılamaz.
- Üçten az uygun konu varsa eksik yer doldurulmaz.
- Telif/lisansı belirsiz görsel, müzik veya ses kullanılmaz.
- İnsan onayı olmadan render/yayın yapılmaz.
