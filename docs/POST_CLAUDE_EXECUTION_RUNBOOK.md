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
5. Kaynak vetosu veya güvenilir kaynak eksikliği, 3.5 altı puan, önemli puan anlaşmazlığı ya da disputed/unverified durumunda konuyu dışarıda bırakır.
6. Üç uygun konu yoksa listeyi doldurmaz.

Beklenen çıktılar:
- `topic_selection/manual_evaluations/comparison/model_comparison.json`
- `topic_selection/manual_evaluations/comparison/common_selection.json`
- `topic_selection/manual_evaluations/comparison/common_selection.md`
- `topic_selection/manual_evaluations/production_queue/production_queue.json`
- Her seçilen konu klasöründe `RESEARCH_AND_SCRIPT_PROMPT.md`, `SOURCE_NOTES.json` ve `VIDEO_ASSET_PLAN.md`

## 3. Otomatik kaynak kontrolü

Her önemli iddia için en az bir güvenilir ve doğrudan ilgili kaynak bulunur. İkinci bağımsız kaynak zorunlu değildir. RSS keşif kaydı tek başına kanıt sayılmaz. Kaynak içeriği iddiayı desteklemiyorsa iddia çıkarılır veya belirsiz olarak ifade edilir. Kaynak kontrolü araştırma aşamasında ChatGPT tarafından yapılır; ayrı insan editör onayı istenmez.

## 4. Senaryo ve üretim

Ortak ilk üç belirlendikten sonra her konu için:
1. Türkçe 45–60 saniyelik özgün anlatım hazırlanır.
2. İngilizce 45–60 saniyelik, global izleyiciye uyarlanmış anlatım hazırlanır.
3. Her önemli iddia en az bir güvenilir ve doğrudan ilgili kaynağa eşleştirilir.
4. 6–8 sahnelik 9:16 storyboard ve özgün/lisanslı görsel planı hazırlanır.
5. Türkçe ve İngilizce ses dosyaları, SRT altyazıları ve ticari kullanım lisansları kaydedilir.
6. `05_VIDEO_SCRIPTS/build_production_pack.py` en az bir AI kontrolünden geçmiş güvenilir kaynağın önemli bir iddiayı desteklediğini kontrol eder.
7. Render manifesti dosya, süre, ses ve görsel lisansı koşullarını doğrular.
8. Önizleme ve nihai video kontrolleri yapılır.

## 5. Video teslimi ve yayın seçimi

Üretimden önce ayrı kaynak veya konu onayı istenmez:
- Türkçe ve İngilizce tamamlanmış videolar teknik kontrolden geçirilir ve proje sahibine sunulur.
- Proje sahibi videoları izleyerek hangilerinin yayınlanacağını seçer. Öncesinde ayrı kaynak veya konu onayı istenmez.

Türkçe ve İngilizce MP4 ayrı üretilir. YouTube'a otomatik yükleme yapılmaz; son yükleme manuel olarak proje sahibi tarafından gerçekleştirilir.

## 6. Değiştirilmeyecek güvenlik kuralları

- Claude değerlendirmesi gelmeden ortak ilk üç seçilmiş gibi davranılmaz.
- Kaynak şartı: önemli iddiaları doğrudan destekleyen en az bir güvenilir kaynak; ikinci bağımsız kaynak zorunlu değildir.
- Kaynak vetosu puanla aşılamaz.
- Üçten az uygun konu varsa eksik yer doldurulmaz.
- Telif/lisansı belirsiz görsel, müzik veya ses kullanılmaz.
- Proje sahibinin seçmediği video yayınlanmaz; yükleme manuel yapılır.
