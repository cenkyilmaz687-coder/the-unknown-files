
"""pytest suite for review_io, import_verified_topics, build_review_report and
apply_review_decisions. No network, no model calls, existing pipeline files untouched.

Run: pytest topic_selection -v
"""
import json
from pathlib import Path

import pytest

import apply_review_decisions as apply_mod
import build_review_report as report_mod
import import_verified_topics as imp
import review_io as rio
import topic_schema as ts

CRITERIA_PATH = Path(__file__).parent / "scoring_criteria.json"


# ----------------------------------------------------------------- fixtures
@pytest.fixture(scope="module")
def criteria():
    return ts.load_criteria(CRITERIA_PATH)


def mk_source(i, pub, link="ok", claim="Konunun temel iddiasını destekler"):
    return ts.Source(f"https://{pub.lower().replace(' ', '')}.example/t{i}", pub, claim, link)


@pytest.fixture
def topics():
    return [
        ts.Topic(f"t{i:02d}", f"Konu {i}", f"Özet {i}",
                 (mk_source(i, "Pub A"), mk_source(i, "Pub B"), mk_source(i, "Pub C", link="failed")))
        for i in range(1, 11)
    ]


def topics_json(topics):
    return {
        "schema_version": ts.SCHEMA_VERSION,
        "topics": [
            {"id": t.id, "title": t.title, "summary": t.summary,
             "sources": [{"url": s.url, "publisher": s.publisher,
                          "claim_supported": s.claim_supported, "link_check": s.link_check}
                         for s in t.sources]}
            for t in topics
        ],
    }


def decision_text(topics, lines, editor="Cenk", day="2026-11-10", rhash=None):
    rhash = rhash or rio.package_hash(topics)
    head = [f"editör: {editor}", f"tarih: {day}", f"rapor: {rhash}", ""]
    return "\n".join(head + lines) + "\n"


NOTE = "Sayfa açıldı, iddia metinde doğrulandı"


def verified_item(i, status="accessible", **extra):
    d = {"title": f"Konu başlığı {i}", "link": f"https://haber{i}.example/a/{i}",
         "link_status": status, "checked_at": "2026-11-10T08:00:00"}
    d.update(extra)
    return d


# ================================================================= review_io
class TestPackageHashAndCodes:
    def test_hash_stable(self, topics):
        assert rio.package_hash(topics) == rio.package_hash(list(topics))
        assert len(rio.package_hash(topics)) == 6

    def test_hash_changes_when_link_check_changes(self, topics):
        h1 = rio.package_hash(topics)
        s = topics[0].sources[0]
        topics[0] = ts.Topic(topics[0].id, topics[0].title, topics[0].summary,
                             (ts.Source(s.url, s.publisher, s.claim_supported, "failed"),) + topics[0].sources[1:])
        assert rio.package_hash(topics) != h1

    def test_hash_changes_when_source_added(self, topics):
        h1 = rio.package_hash(topics)
        topics[0] = ts.Topic(topics[0].id, topics[0].title, "", topics[0].sources + (mk_source(1, "Pub D"),))
        assert rio.package_hash(topics) != h1

    def test_codes(self, topics):
        codes = rio.source_codes(topics)
        assert codes["T01.1"] == ("t01", ts.normalize_url(topics[0].sources[0].url))
        assert codes["T10.3"][0] == "t10"
        assert len(codes) == 30


class TestParseDecisions:
    CODES = {"T01.1", "T01.2", "T02.1"}

    def parse(self, text):
        return rio.parse_decisions(text, self.CODES)

    def test_basic(self):
        p = self.parse("editör: Cenk\ntarih: 2026-11-10\nrapor: abc123\nT01.1 onay | not metni burada\nT01.2 ret | neden\n")
        assert p.errors == []
        assert (p.editor, p.reviewed_on, p.report_hash) == ("Cenk", "2026-11-10", "abc123")
        assert [(d.code, d.status, d.note) for d in p.decisions] == [
            ("T01.1", "approved", "not metni burada"), ("T01.2", "rejected", "neden")]

    @pytest.mark.parametrize("word,status", [
        ("onay", "approved"), ("ONAY", "approved"), ("a", "approved"), ("approved", "approved"),
        ("ret", "rejected"), ("r", "rejected"), ("rejected", "rejected"),
        ("bekle", "pending"), ("b", "pending"), ("pending", "pending")])
    def test_status_words(self, word, status):
        assert self.parse(f"T01.1 {word} | x").decisions[0].status == status

    def test_code_case_insensitive(self):
        assert self.parse("t01.1 onay | x").decisions[0].code == "T01.1"

    def test_note_may_contain_pipes_and_extra_spaces(self):
        d = self.parse("T01.1 onay |  a | b   c ").decisions[0]
        assert d.note == "a | b c"

    def test_no_space_before_pipe(self):
        d = self.parse("T01.1 onay|not").decisions[0]
        assert (d.status, d.note) == ("approved", "not")

    def test_empty_note_without_pipe(self):
        assert self.parse("T01.1 bekle").decisions[0].note == ""

    def test_comments_and_blank_lines_ignored(self):
        assert self.parse("# yorum\n\n   \nT01.1 bekle |\n").errors == []

    def test_turkish_dotted_capital_header(self):
        assert self.parse("EDİTÖR: Ayşe").editor == "Ayşe"

    def test_unknown_code(self):
        assert any("bilinmeyen kod T09.9" in e for e in self.parse("T09.9 onay | x").errors)

    def test_unknown_status(self):
        assert any("bilinmeyen karar" in e for e in self.parse("T01.1 belki | x").errors)

    def test_duplicate_code(self):
        assert any("birden fazla" in e for e in self.parse("T01.1 onay | x\nT01.1 ret | y").errors)

    def test_unparseable_line(self):
        assert any("anlaşılamadı" in e for e in self.parse("merhaba dünya").errors)

    def test_bad_date(self):
        assert any("tarih" in e for e in self.parse("tarih: dün").errors)


class TestMerge:
    def setup_method(self):
        self.codes = {"T01.1": ("t01", "https://a.example/1"), "T01.2": ("t01", "https://b.example/1")}

    def dec(self, code, status, note="not"):
        return rio.Decision(code, status, note, 1)

    def old(self, status="approved", note="eski not", reviewer="Ali", day="2026-10-01"):
        return {"topic_id": "t01", "url": "https://a.example/1", "status": status,
                "reviewer": reviewer, "reviewed_at": day, "note": note}

    def test_creates_entry(self):
        merged, changes, need = rio.merge_reviews([], [self.dec("T01.1", "approved")], self.codes, "Cenk", "2026-11-10")
        assert merged[0]["reviewer"] == "Cenk" and merged[0]["reviewed_at"] == "2026-11-10"
        assert changes == ["T01.1: approved"] and need == []

    def test_unchanged_keeps_original_reviewer_and_date(self):
        merged, changes, _ = rio.merge_reviews([self.old()], [self.dec("T01.1", "approved", "eski not")],
                                               self.codes, "Cenk", "2026-11-10")
        assert merged[0]["reviewer"] == "Ali" and merged[0]["reviewed_at"] == "2026-10-01" and changes == []

    def test_changed_note_replaces(self):
        merged, changes, _ = rio.merge_reviews([self.old()], [self.dec("T01.1", "approved", "yeni not")],
                                               self.codes, "Cenk", "2026-11-10")
        assert merged[0]["reviewer"] == "Cenk" and merged[0]["note"] == "yeni not" and changes

    def test_bekle_resets_existing(self):
        merged, changes, _ = rio.merge_reviews([self.old()], [self.dec("T01.1", "pending", "")],
                                               self.codes, "Cenk", "2026-11-10")
        assert merged == [] and "sıfırlandı" in changes[0]

    def test_bekle_without_existing_writes_nothing(self):
        merged, changes, _ = rio.merge_reviews([], [self.dec("T01.1", "pending", "")], self.codes, "Cenk", "2026-11-10")
        assert merged == [] and changes == []

    def test_missing_editor_reported_only_for_real_changes(self):
        _, _, need = rio.merge_reviews([], [self.dec("T01.1", "approved")], self.codes, "", "2026-11-10")
        assert need == ["T01.1"]
        _, _, need2 = rio.merge_reviews([self.old()], [self.dec("T01.1", "approved", "eski not")],
                                        self.codes, "", "2026-11-10")
        assert need2 == []

    def test_orphans_split(self):
        stale = {"topic_id": "t99", "url": "https://x.example", "status": "approved"}
        keep, orphans = rio.split_orphans([self.old(), stale], self.codes)
        assert keep == [self.old()] and orphans == [stale]


# ===================================================== import_verified_topics
class TestConvertVerified:
    def test_link_status_maps_only_to_link_check(self):
        topics, _ = imp.convert_verified([verified_item(1, "accessible"), verified_item(2, "unavailable")])
        assert topics[0]["sources"][0]["link_check"] == "ok"
        assert topics[1]["sources"][0]["link_check"] == "failed"

    @pytest.mark.parametrize("status", [None, "weird", ""])
    def test_unknown_status_is_unchecked_with_warning(self, status):
        item = verified_item(1)
        item["link_status"] = status
        topics, warnings = imp.convert_verified([item])
        assert topics[0]["sources"][0]["link_check"] == "unchecked" and warnings

    def test_accessible_never_creates_trust_or_review_fields(self):
        topics, _ = imp.convert_verified([verified_item(1, "accessible")])
        src = topics[0]["sources"][0]
        forbidden = {"reliable", "supports_claim", "status", "reviewer", "approved", "reviews", "reviewed_at"}
        assert forbidden.isdisjoint(src) and forbidden.isdisjoint(topics[0])

    def test_claim_is_labelled_rss_title(self):
        topics, _ = imp.convert_verified([verified_item(1)])
        assert topics[0]["sources"][0]["claim_supported"] == "RSS başlığı: Konu başlığı 1"

    def test_publisher_from_source_field_else_host_without_www(self):
        a, _ = imp.convert_verified([verified_item(1, source="Reuters")])
        b, _ = imp.convert_verified([{"title": "x y z", "link": "https://www.bbc.co.uk/n/1", "link_status": "accessible"}])
        assert a[0]["sources"][0]["publisher"] == "Reuters"
        assert b[0]["sources"][0]["publisher"] == "bbc.co.uk"

    def test_ids_stable_and_unique(self):
        t1, _ = imp.convert_verified([verified_item(1), verified_item(2)])
        t2, _ = imp.convert_verified([verified_item(1), verified_item(2)])
        assert [t["id"] for t in t1] == [t["id"] for t in t2]
        assert len({t["id"] for t in t1}) == 2 and t1[0]["id"].startswith("t")

    def test_duplicate_links_deduped(self):
        topics, warnings = imp.convert_verified([verified_item(1), verified_item(1)])
        assert len(topics) == 1 and any("tekrar" in w for w in warnings)

    def test_missing_link_keeps_topic_without_sources(self):
        topics, warnings = imp.convert_verified([{"title": "Linksiz konu", "link": ""}])
        assert topics[0]["sources"] == [] and warnings

    def test_non_dict_skipped(self):
        topics, warnings = imp.convert_verified(["x", verified_item(1)])
        assert len(topics) == 1 and warnings

    def test_summary_passthrough(self):
        topics, _ = imp.convert_verified([verified_item(1, summary="kısa özet")])
        assert topics[0]["summary"] == "kısa özet"


class TestExtras:
    IDS = {"tabc123", "tdef456"}

    def test_parse_ok(self):
        extras, errors = imp.parse_extra_sources(
            "# yorum\n\ntabc123 | BBC | https://bbc.example/x | iddia metni burada\n", self.IDS)
        assert errors == [] and extras[0][0] == "tabc123"
        assert extras[0][1]["link_check"] == "unchecked"

    def test_id_case_insensitive(self):
        extras, errors = imp.parse_extra_sources("TABC123 | BBC | https://b.example | iddia metni burada", self.IDS)
        assert errors == [] and extras[0][0] == "tabc123"

    def test_claim_may_contain_pipe(self):
        extras, _ = imp.parse_extra_sources("tabc123 | BBC | https://b.example | a | b iddia", self.IDS)
        assert extras[0][1]["claim_supported"] == "a | b iddia"

    @pytest.mark.parametrize("line", [
        "tabc123 | BBC | https://b.example",
        "tzzz999 | BBC | https://b.example | iddia metni burada",
        "tabc123 |  | https://b.example | iddia metni burada",
        "tabc123 | BBC | ftp://b.example | iddia metni burada",
        "tabc123 | BBC | file:///etc/passwd | iddia metni burada",
        "tabc123 | BBC | https://b.example | kısa",
    ])
    def test_bad_lines(self, line):
        extras, errors = imp.parse_extra_sources(line, self.IDS)
        assert extras == [] and len(errors) == 1

    def test_duplicate_url_rejected(self):
        topics, _ = imp.convert_verified([verified_item(1)])
        url = topics[0]["sources"][0]["url"]
        errors = imp.merge_extras(topics, [(topics[0]["id"], {"url": url + "/", "publisher": "X",
                                                              "claim_supported": "iddia metni burada",
                                                              "link_check": "unchecked"})])
        assert errors and len(topics[0]["sources"]) == 1


class TestLinkChecking:
    def test_only_unchecked_probed_and_verify_results_never_overwritten(self):
        topics = [{"id": "t1", "title": "", "summary": "", "sources": [
            {"url": "https://a.example", "link_check": "ok"},
            {"url": "https://b.example", "link_check": "failed"},
            {"url": "https://c.example", "link_check": "unchecked"},
            {"url": "https://d.example", "link_check": "unchecked"}]}]
        probed = []

        def fake(url):
            probed.append(url)
            return url.startswith("https://c")

        n = imp.check_unchecked_links(topics, fake, "2026-11-10T09:00:00")
        s = topics[0]["sources"]
        assert n == 2 and probed == ["https://c.example", "https://d.example"]
        assert [x["link_check"] for x in s] == ["ok", "failed", "ok", "failed"]

    def test_probe_rejects_non_http(self):
        assert imp.probe_link("file:///etc/passwd") is False
        assert imp.probe_link("") is False


class TestBuildPackage:
    def items(self, n=10):
        return [verified_item(i) for i in range(1, n + 1)]

    def test_roundtrip_through_load_topics(self, tmp_path, criteria):
        pkg, _, errors = imp.build_package(self.items())
        assert errors == []
        p = tmp_path / "topics.json"
        p.write_text(json.dumps(pkg), encoding="utf-8")
        loaded = ts.load_topics(p, criteria)
        assert len(loaded) == 10 and loaded[0].sources[0].link_check == "ok"

    def test_link_open_alone_never_clears_a_topic(self, tmp_path, criteria):
        """Decision: link status and editor approval stay completely separate."""
        pkg, _, _ = imp.build_package(self.items())
        for t in pkg["topics"]:
            t["sources"].append({"url": f"https://b.example/{t['id']}", "publisher": "Başka Yayıncı",
                                 "claim_supported": "aynı iddiayı destekler", "link_check": "ok"})
        p = tmp_path / "topics.json"
        p.write_text(json.dumps(pkg), encoding="utf-8")
        for t in ts.load_topics(p, criteria):
            assert all(s.link_check == "ok" for s in t.sources)
            chk = ts.final_source_check(t, [], criteria)
            assert chk.status == ts.FINAL_AWAITING and not chk.selectable

    def test_extra_errors_block_package(self):
        pkg, _, errors = imp.build_package(self.items(), "tyok | A | https://a.example | iddia metni burada")
        assert pkg is None and errors

    def test_extras_are_merged_unchecked_then_probed(self):
        base, _, _ = imp.build_package(self.items(2))
        tid = base["topics"][0]["id"]
        text = f"{tid} | Başka Yayıncı | https://baska.example/x | aynı iddiayı destekler"
        pkg, warnings, errors = imp.build_package(self.items(2), text, prober=lambda u: True, now="2026-11-10T09:00:00")
        extra = pkg["topics"][0]["sources"][1]
        assert errors == [] and extra["link_check"] == "ok" and extra["link_checked_at"] == "2026-11-10T09:00:00"
        assert pkg["topics"][0]["sources"][0]["link_check"] == "ok"


class TestImportMain:
    def test_end_to_end(self, tmp_path):
        vf = tmp_path / "verified_topics.json"
        vf.write_text(json.dumps([verified_item(i) for i in range(1, 11)]), encoding="utf-8")
        out = tmp_path / "out" / "topics.json"
        assert imp.main(["--input", str(vf), "--extras", str(tmp_path / "none.txt"), "--output", str(out)]) == 0
        assert len(json.loads(out.read_text(encoding="utf-8"))["topics"]) == 10

    def test_extras_error_writes_nothing(self, tmp_path):
        vf = tmp_path / "v.json"
        vf.write_text(json.dumps([verified_item(1)]), encoding="utf-8")
        ex = tmp_path / "e.txt"
        ex.write_text("tyok | A | https://a.example | iddia metni burada", encoding="utf-8")
        out = tmp_path / "topics.json"
        assert imp.main(["--input", str(vf), "--extras", str(ex), "--output", str(out)]) == 1
        assert not out.exists()

    def test_missing_input(self, tmp_path):
        assert imp.main(["--input", str(tmp_path / "x.json"), "--output", str(tmp_path / "o.json")]) == 1

    def test_check_links_uses_injected_prober(self, tmp_path):
        vf = tmp_path / "v.json"
        vf.write_text(json.dumps([verified_item(1)]), encoding="utf-8")
        base, _, _ = imp.build_package([verified_item(1)])
        ex = tmp_path / "e.txt"
        ex.write_text(f"{base['topics'][0]['id']} | Y | https://y.example/1 | aynı iddiayı destekler", encoding="utf-8")
        out = tmp_path / "topics.json"
        assert imp.main(["--input", str(vf), "--extras", str(ex), "--output", str(out), "--check-links"],
                        prober=lambda u: False) == 0
        src = json.loads(out.read_text(encoding="utf-8"))["topics"][0]["sources"]
        assert [s["link_check"] for s in src] == ["ok", "failed"]


# ============================================================ build_review_report
class TestReport:
    def render(self, topics, criteria, reviews=(), evals=None):
        return report_mod.render_report(topics, criteria, list(reviews), evals, "2026-11-10")

    def approved(self, topic, src, note=NOTE):
        return {"topic_id": topic.id, "url": src.url, "status": "approved", "reviewer": "Cenk",
                "reviewed_at": "2026-11-10", "note": note}

    def test_shows_codes_publisher_url_claim(self, topics, criteria):
        text = self.render(topics, criteria)
        s = topics[2].sources[1]
        assert "T03.2 · Pub B" in text and s.url in text and s.claim_supported in text
        assert "T10.3" in text and text.count("### T") == 30

    def test_states_link_is_not_trust(self, topics, criteria):
        text = self.render(topics, criteria)
        assert "güvenilirlik veya iddia kanıtı değildir" in text
        assert "**göstermez**" in text

    def test_accessible_link_alone_shows_pending_decision(self, topics, criteria):
        text = self.render(topics, criteria)
        assert "ONAYLI" not in text and "REDDEDİLDİ" not in text
        assert text.count("📝 Editör kararı: BEKLİYOR") == 30

    def test_failed_link_hint(self, topics, criteria):
        assert "bağlantı açılana kadar onaylanamaz" in self.render(topics, criteria)

    def test_approved_shows_reviewer_date_note(self, topics, criteria):
        t = topics[0]
        text = self.render(topics, criteria, [self.approved(t, t.sources[0])])
        assert "ONAYLI — Cenk, 2026-11-10" in text and NOTE in text

    def test_topic_status_awaiting_then_cleared(self, topics, criteria):
        t = topics[0]
        one = self.render(topics, criteria, [self.approved(t, t.sources[0])])
        assert "✅ kaynak şartı sağlandı" in one

        two = self.render(topics, criteria, [
            self.approved(t, t.sources[0]),
            self.approved(t, t.sources[1])
        ])
        assert "✅ kaynak şartı sağlandı" in two

    def test_model_opinion_labelled_not_approval(self, topics, criteria):
        t = topics[0]
        evals = {"claude": {"evaluations": [{"topic_id": t.id, "source_assessments": [
            {"url": t.sources[0].url, "reliable": True, "supports_claim": False}]}]}}
        text = self.render(topics, criteria, evals=evals)
        assert "Model görüşü (onay değildir): Claude: güvenilir ✔, iddiayı destekliyor ✖" in text
        assert "ONAYLI" not in text

    def test_malformed_evaluations_ignored(self, topics, criteria):
        text = self.render(topics, criteria, evals={"claude": "bozuk", "chatgpt": {"evaluations": [1, None]}})
        assert "Model görüşü" not in text

    def test_topic_without_sources(self, criteria):
        t = [ts.Topic(f"t{i}", f"K{i}", "", ()) for i in range(10)]
        text = report_mod.render_report(t, criteria, [], None, "")
        assert "kaynağı yok" in text and "⛔ veto" in text


class TestDecisionsTemplate:
    def test_all_sources_default_to_bekle(self, topics):
        text = report_mod.render_decisions_template(topics, [], rio.package_hash(topics), "2026-11-10")
        lines = [l for l in text.splitlines() if l.startswith("T")]
        assert len(lines) == 30 and all(" bekle |" in l or l.endswith(" bekle |") for l in lines)
        assert f"rapor: {rio.package_hash(topics)}" in text

    def test_template_parses_cleanly(self, topics):
        text = report_mod.render_decisions_template(topics, [], rio.package_hash(topics), "2026-11-10")
        p = rio.parse_decisions(text, set(rio.source_codes(topics)))
        assert p.errors == [] and len(p.decisions) == 30

    def test_existing_reviews_prefilled(self, topics):
        t = topics[0]
        review = {"topic_id": t.id, "url": t.sources[0].url, "status": "approved",
                  "reviewer": "Ali", "reviewed_at": "2026-10-01", "note": NOTE}
        text = report_mod.render_decisions_template(topics, [review], rio.package_hash(topics), "2026-11-10")
        assert f"T01.1 onay | {NOTE}" in text

    def test_template_json_is_valid_and_all_pending(self, topics, criteria):
        doc = report_mod.render_template_json(topics, rio.package_hash(topics))
        assert ts.validate_source_reviews(doc, criteria, topics) == []
        assert {r["status"] for r in doc["reviews"]} == {"pending"} and len(doc["reviews"]) == 30

    def test_install_template_created_kept_replaced(self, tmp_path):
        p = tmp_path / "d" / "review_decisions.txt"
        assert report_mod.install_template(p, "rapor: aaa111\n", "aaa111") == "created"
        p.write_text("editör: Cenk\nrapor: aaa111\nT01.1 onay | benim notum burada\n", encoding="utf-8")
        assert report_mod.install_template(p, "rapor: aaa111\nYENI\n", "aaa111") == "kept"
        assert "benim notum" in p.read_text(encoding="utf-8")
        assert report_mod.install_template(p, "rapor: bbb222\nYENI\n", "bbb222") == "replaced"
        assert "YENI" in p.read_text(encoding="utf-8")


class TestReportMain:
    def write_topics(self, tmp_path, topics):
        p = tmp_path / "topics.json"
        p.write_text(json.dumps(topics_json(topics)), encoding="utf-8")
        return p

    def test_writes_three_outputs(self, tmp_path, topics):
        p = self.write_topics(tmp_path, topics)
        out = tmp_path / "out"
        rc = report_mod.main(["--topics", str(p), "--reviews", str(tmp_path / "none.json"),
                              "--evaluations-dir", str(tmp_path / "nox"), "--out-dir", str(out), "--today", "2026-11-10"])
        assert rc == 0
        assert {f.name for f in out.iterdir()} == {"source_review_report.md", "review_decisions.txt",
                                                    "source_review_template.json"}

    def test_invalid_existing_reviews_stop(self, tmp_path, topics):
        p = self.write_topics(tmp_path, topics)
        bad = tmp_path / "r.json"
        bad.write_text(json.dumps({"schema_version": "0", "reviews": []}), encoding="utf-8")
        assert report_mod.main(["--topics", str(p), "--reviews", str(bad), "--out-dir", str(tmp_path / "o")]) == 1

    def test_wrong_topic_count_stops(self, tmp_path, topics):
        p = self.write_topics(tmp_path, topics[:5])
        assert report_mod.main(["--topics", str(p), "--out-dir", str(tmp_path / "o")]) == 1


# ======================================================= apply_review_decisions
class TestApply:
    def run(self, topics, criteria, lines, existing=None, **kw):
        return apply_mod.apply_decisions(topics, criteria, existing, decision_text(topics, lines, **kw), "2026-11-10")

    def test_two_approvals_clear_a_topic(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.1 onay | {NOTE}", f"T01.2 onay | {NOTE}"])
        assert res.errors == []
        assert res.checks[0].status == ts.FINAL_CLEARED and res.checks[0].selectable
        assert res.doc["reviews"][0]["reviewer"] == "Cenk"
        assert res.doc["report_hash"] == rio.package_hash(topics)

    def test_one_approval_clears_topic(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.1 onay | {NOTE}"])
        assert res.checks[0].status == ts.FINAL_CLEARED
        assert res.checks[0].selectable

    def test_stale_report_hash_rejected(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.1 onay | {NOTE}"], rhash="000000")
        assert res.doc is None and any("eski bir rapora" in e for e in res.errors)

    def test_missing_report_line_rejected(self, topics, criteria):
        res = apply_mod.apply_decisions(topics, criteria, None, f"editör: Cenk\nT01.1 onay | {NOTE}", "2026-11-10")
        assert res.doc is None and any("'rapor:' satırı yok" in e for e in res.errors)

    def test_missing_editor_rejected(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.1 onay | {NOTE}"], editor="")
        assert res.doc is None and any("editör" in e for e in res.errors)

    def test_note_required(self, topics, criteria):
        res = self.run(topics, criteria, ["T01.1 onay |"])
        assert res.doc is None and any("editör notu" in e for e in res.errors)

    def test_cannot_approve_source_whose_link_failed(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.3 onay | {NOTE}"])
        assert res.doc is None and any("onaylanamaz" in e for e in res.errors)

    def test_can_approve_without_ok_link_is_impossible_but_reject_is_allowed(self, topics, criteria):
        res = self.run(topics, criteria, ["T01.3 ret | Bağlantı açılmıyor, doğrulanamadı"])
        assert res.errors == [] and res.doc["reviews"][0]["status"] == "rejected"

    def test_parse_errors_block_everything(self, topics, criteria):
        res = self.run(topics, criteria, [f"T01.1 onay | {NOTE}", "T99.9 onay | x"])
        assert res.doc is None and any("bilinmeyen kod" in e for e in res.errors)

    def test_idempotent(self, topics, criteria):
        lines = [f"T01.1 onay | {NOTE}", "T01.2 ret | İddia kaynakta geçmiyor"]
        first = self.run(topics, criteria, lines)
        second = self.run(topics, criteria, lines, existing=first.doc, editor="Başka Editör", day="2026-12-01")
        assert second.doc["reviews"] == first.doc["reviews"] and second.changes == []

    def test_untouched_generated_template_changes_nothing(self, topics, criteria):
        first = self.run(topics, criteria, [f"T01.1 onay | {NOTE}"])
        tmpl = report_mod.render_decisions_template(topics, first.doc["reviews"], rio.package_hash(topics), "2026-11-10")
        again = apply_mod.apply_decisions(topics, criteria, first.doc, tmpl, "2026-11-10")
        assert again.errors == [] and again.changes == [] and again.doc["reviews"] == first.doc["reviews"]

    def test_bekle_resets_review(self, topics, criteria):
        first = self.run(topics, criteria, [f"T01.1 onay | {NOTE}"])
        res = self.run(topics, criteria, ["T01.1 bekle |"], existing=first.doc)
        assert res.doc["reviews"] == [] and res.checks[0].approved_independent == 0

    def test_orphan_reviews_dropped_with_warning(self, topics, criteria):
        stale = {"topic_id": "t99", "url": "https://x.example", "status": "approved",
                 "reviewer": "Ali", "reviewed_at": "2026-10-01", "note": NOTE}
        res = self.run(topics, criteria, ["T01.1 bekle |"], existing={"reviews": [stale]})
        assert res.errors == [] and res.doc["reviews"] == [] and any("atıldı" in w for w in res.warnings)

    def test_same_publisher_approved_twice_still_one(self, criteria):
        t = [
            ts.Topic(
                f"t{i}", f"K{i}", "",
                (
                    mk_source(i, "Pub A"),
                    ts.Source(
                        f"https://other{i}.example/1",
                        "pub a",
                        "iddia metni burada",
                        "ok"
                    )
                )
            )
            for i in range(10)
        ]

        res = apply_mod.apply_decisions(
            t,
            criteria,
            None,
            decision_text(t, [
                f"T01.1 onay | {NOTE}",
                f"T01.2 onay | {NOTE}"
            ]),
            "2026-11-10"
        )

        assert res.checks[0].approved_independent == 1
        assert res.checks[0].selectable

    def test_date_defaults_to_today(self, topics, criteria):
        text = f"rapor: {rio.package_hash(topics)}\neditör: Cenk\nT01.1 onay | {NOTE}\n"
        res = apply_mod.apply_decisions(topics, criteria, None, text, "2026-11-11")
        assert res.doc["reviews"][0]["reviewed_at"] == "2026-11-11"


class TestApplyMain:
    def setup_files(self, tmp_path, topics, lines):
        tp = tmp_path / "topics.json"
        tp.write_text(json.dumps(topics_json(topics)), encoding="utf-8")
        dp = tmp_path / "review_decisions.txt"
        dp.write_text(decision_text(topics, lines), encoding="utf-8")
        return tp, dp, tmp_path / "source_review.json"

    def argv(self, tp, dp, rp, *extra):
        return ["--topics", str(tp), "--decisions", str(dp), "--reviews", str(rp), "--today", "2026-11-10", *extra]

    def test_writes_file_and_backup_on_second_run(self, tmp_path, topics):
        tp, dp, rp = self.setup_files(tmp_path, topics, [f"T01.1 onay | {NOTE}"])
        assert apply_mod.main(self.argv(tp, dp, rp)) == 0
        assert json.loads(rp.read_text(encoding="utf-8"))["reviews"][0]["status"] == "approved"
        assert not (tmp_path / "source_review.bak.json").exists()
        dp.write_text(decision_text(topics, [f"T01.1 onay | {NOTE}", f"T01.2 onay | {NOTE}"]), encoding="utf-8")
        assert apply_mod.main(self.argv(tp, dp, rp)) == 0
        bak = json.loads((tmp_path / "source_review.bak.json").read_text(encoding="utf-8"))
        assert len(bak["reviews"]) == 1 and len(json.loads(rp.read_text(encoding="utf-8"))["reviews"]) == 2

    def test_dry_run_writes_nothing(self, tmp_path, topics):
        tp, dp, rp = self.setup_files(tmp_path, topics, [f"T01.1 onay | {NOTE}"])
        assert apply_mod.main(self.argv(tp, dp, rp, "--dry-run")) == 0
        assert not rp.exists()

    def test_errors_leave_existing_file_untouched(self, tmp_path, topics):
        tp, dp, rp = self.setup_files(tmp_path, topics, [f"T01.1 onay | {NOTE}"])
        assert apply_mod.main(self.argv(tp, dp, rp)) == 0
        before = rp.read_text(encoding="utf-8")
        dp.write_text(decision_text(topics, ["T01.2 onay |"]), encoding="utf-8")
        assert apply_mod.main(self.argv(tp, dp, rp)) == 1
        assert rp.read_text(encoding="utf-8") == before and not (tmp_path / "source_review.bak.json").exists()

    def test_missing_decisions_file(self, tmp_path, topics):
        tp, dp, rp = self.setup_files(tmp_path, topics, [])
        dp.unlink()
        assert apply_mod.main(self.argv(tp, dp, rp)) == 1

    def test_corrupt_existing_reviews(self, tmp_path, topics):
        tp, dp, rp = self.setup_files(tmp_path, topics, [f"T01.1 onay | {NOTE}"])
        rp.write_text("{bozuk", encoding="utf-8")
        assert apply_mod.main(self.argv(tp, dp, rp)) == 1
