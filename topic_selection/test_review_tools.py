
"""pytest suite for review_io, import_verified_topics, build_review_report and
apply_review_decisions. No network, no model calls.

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


def mk_source(
    i,
    pub,
    link="ok",
    claim="Konunun temel iddiasını destekler",
    source_type="independent_candidate",
):
    return ts.Source(
        f"https://{pub.lower().replace(' ', '')}.example/t{i}",
        pub,
        claim,
        link,
        source_type=source_type,
    )


@pytest.fixture
def topics():
    return [
        ts.Topic(
            f"t{i:02d}",
            f"Konu {i}",
            f"Özet {i}",
            (
                mk_source(i, "Pub A"),
                mk_source(i, "Pub B"),
                mk_source(i, "Pub C", link="failed"),
            ),
        )
        for i in range(1, 11)
    ]


def topics_json(topics):
    return {
        "schema_version": ts.SCHEMA_VERSION,
        "topics": [
            {
                "id": topic.id,
                "title": topic.title,
                "summary": topic.summary,
                "sources": [
                    {
                        "url": source.url,
                        "publisher": source.publisher,
                        "claim_supported": source.claim_supported,
                        "link_check": source.link_check,
                        "source_type": source.source_type,
                    }
                    for source in topic.sources
                ],
            }
            for topic in topics
        ],
    }


def decision_text(
    topics,
    lines,
    editor="Cenk",
    day="2026-11-10",
    rhash=None,
):
    rhash = rhash or rio.package_hash(topics)
    head = [
        f"editör: {editor}",
        f"tarih: {day}",
        f"rapor: {rhash}",
        "",
    ]
    return "\n".join(head + lines) + "\n"


NOTE = "Sayfa açıldı, iddia metinde doğrulandı"


def verified_item(i, status="accessible", **extra):
    data = {
        "title": f"Konu başlığı {i}",
        "link": f"https://haber{i}.example/a/{i}",
        "link_status": status,
        "checked_at": "2026-11-10T08:00:00",
    }
    data.update(extra)
    return data


# ================================================================= review_io

class TestPackageHashAndCodes:

    def test_hash_stable(self, topics):
        assert rio.package_hash(topics) == rio.package_hash(list(topics))
        assert len(rio.package_hash(topics)) == 6

    def test_hash_changes_when_link_check_changes(self, topics):
        old_hash = rio.package_hash(topics)
        source = topics[0].sources[0]

        topics[0] = ts.Topic(
            topics[0].id,
            topics[0].title,
            topics[0].summary,
            (
                ts.Source(
                    source.url,
                    source.publisher,
                    source.claim_supported,
                    "failed",
                ),
            ) + topics[0].sources[1:],
        )

        assert rio.package_hash(topics) != old_hash

    def test_hash_changes_when_source_added(self, topics):
        old_hash = rio.package_hash(topics)

        topics[0] = ts.Topic(
            topics[0].id,
            topics[0].title,
            "",
            topics[0].sources + (mk_source(1, "Pub D"),),
        )

        assert rio.package_hash(topics) != old_hash

    def test_codes(self, topics):
        codes = rio.source_codes(topics)

        assert codes["T01.1"] == (
            "t01",
            ts.normalize_url(topics[0].sources[0].url),
        )
        assert codes["T10.3"][0] == "t10"
        assert len(codes) == 30


class TestParseDecisions:

    CODES = {"T01.1", "T01.2", "T02.1"}

    def parse(self, text):
        return rio.parse_decisions(text, self.CODES)

    def test_basic(self):
        parsed = self.parse(
            "editör: Cenk\n"
            "tarih: 2026-11-10\n"
            "rapor: abc123\n"
            "T01.1 onay | not metni burada\n"
            "T01.2 ret | neden\n"
        )

        assert parsed.errors == []
        assert (
            parsed.editor,
            parsed.reviewed_on,
            parsed.report_hash,
        ) == ("Cenk", "2026-11-10", "abc123")

        assert [
            (decision.code, decision.status, decision.note)
            for decision in parsed.decisions
        ] == [
            ("T01.1", "approved", "not metni burada"),
            ("T01.2", "rejected", "neden"),
        ]

    @pytest.mark.parametrize(
        "word,status",
        [
            ("onay", "approved"),
            ("ONAY", "approved"),
            ("a", "approved"),
            ("approved", "approved"),
            ("ret", "rejected"),
            ("r", "rejected"),
            ("rejected", "rejected"),
            ("bekle", "pending"),
            ("b", "pending"),
            ("pending", "pending"),
        ],
    )
    def test_status_words(self, word, status):
        assert self.parse(
            f"T01.1 {word} | x"
        ).decisions[0].status == status

    def test_code_case_insensitive(self):
        assert self.parse(
            "t01.1 onay | x"
        ).decisions[0].code == "T01.1"

    def test_note_may_contain_pipes_and_extra_spaces(self):
        decision = self.parse(
            "T01.1 onay |  a | b   c "
        ).decisions[0]

        assert decision.note == "a | b c"

    def test_no_space_before_pipe(self):
        decision = self.parse(
            "T01.1 onay|not"
        ).decisions[0]

        assert (decision.status, decision.note) == (
            "approved",
            "not",
        )

    def test_empty_note_without_pipe(self):
        assert self.parse(
            "T01.1 bekle"
        ).decisions[0].note == ""

    def test_comments_and_blank_lines_ignored(self):
        parsed = self.parse(
            "# yorum\n\n   \nT01.1 bekle |\n"
        )
        assert parsed.errors == []

    def test_turkish_dotted_capital_header(self):
        assert self.parse(
            "EDİTÖR: Ayşe"
        ).editor == "Ayşe"

    def test_unknown_code(self):
        parsed = self.parse("T09.9 onay | x")
        assert any(
            "bilinmeyen kod T09.9" in error
            for error in parsed.errors
        )

    def test_unknown_status(self):
        parsed = self.parse("T01.1 belki | x")
        assert any(
            "bilinmeyen karar" in error
            for error in parsed.errors
        )

    def test_duplicate_code(self):
        parsed = self.parse(
            "T01.1 onay | x\nT01.1 ret | y"
        )
        assert any(
            "birden fazla" in error
            for error in parsed.errors
        )

    def test_unparseable_line(self):
        parsed = self.parse("merhaba dünya")
        assert any(
            "anlaşılamadı" in error
            for error in parsed.errors
        )

    def test_bad_date(self):
        parsed = self.parse("tarih: dün")
        assert any(
            "tarih" in error
            for error in parsed.errors
        )


class TestMerge:

    def setup_method(self):
        self.codes = {
            "T01.1": ("t01", "https://a.example/1"),
            "T01.2": ("t01", "https://b.example/1"),
        }

    def dec(self, code, status, note="not"):
        return rio.Decision(code, status, note, 1)

    def old(
        self,
        status="approved",
        note="eski not",
        reviewer="Ali",
        day="2026-10-01",
    ):
        return {
            "topic_id": "t01",
            "url": "https://a.example/1",
            "status": status,
            "reviewer": reviewer,
            "reviewed_at": day,
            "note": note,
        }

    def test_creates_entry(self):
        merged, changes, needs = rio.merge_reviews(
            [],
            [self.dec("T01.1", "approved")],
            self.codes,
            "Cenk",
            "2026-11-10",
        )

        assert merged[0]["reviewer"] == "Cenk"
        assert merged[0]["reviewed_at"] == "2026-11-10"
        assert changes == ["T01.1: approved"]
        assert needs == []

    def test_unchanged_keeps_original_reviewer_and_date(self):
        merged, changes, _ = rio.merge_reviews(
            [self.old()],
            [self.dec("T01.1", "approved", "eski not")],
            self.codes,
            "Cenk",
            "2026-11-10",
        )

        assert merged[0]["reviewer"] == "Ali"
        assert merged[0]["reviewed_at"] == "2026-10-01"
        assert changes == []

    def test_changed_note_replaces(self):
        merged, changes, _ = rio.merge_reviews(
            [self.old()],
            [self.dec("T01.1", "approved", "yeni not")],
            self.codes,
            "Cenk",
            "2026-11-10",
        )

        assert merged[0]["reviewer"] == "Cenk"
        assert merged[0]["note"] == "yeni not"
        assert changes

    def test_bekle_resets_existing(self):
        merged, changes, _ = rio.merge_reviews(
            [self.old()],
            [self.dec("T01.1", "pending", "")],
            self.codes,
            "Cenk",
            "2026-11-10",
        )

        assert merged == []
        assert "sıfırlandı" in changes[0]

    def test_bekle_without_existing_writes_nothing(self):
        merged, changes, _ = rio.merge_reviews(
            [],
            [self.dec("T01.1", "pending", "")],
            self.codes,
            "Cenk",
            "2026-11-10",
        )

        assert merged == []
        assert changes == []

    def test_missing_editor_reported_only_for_real_changes(self):
        _, _, needs = rio.merge_reviews(
            [],
            [self.dec("T01.1", "approved")],
            self.codes,
            "",
            "2026-11-10",
        )
        assert needs == ["T01.1"]

        _, _, needs_again = rio.merge_reviews(
            [self.old()],
            [self.dec("T01.1", "approved", "eski not")],
            self.codes,
            "",
            "2026-11-10",
        )
        assert needs_again == []

    def test_orphans_split(self):
        stale = {
            "topic_id": "t99",
            "url": "https://x.example",
            "status": "approved",
        }

        keep, orphans = rio.split_orphans(
            [self.old(), stale],
            self.codes,
        )

        assert keep == [self.old()]
        assert orphans == [stale]


# ===================================================== import_verified_topics

class TestConvertVerified:

    def test_link_status_maps_only_to_link_check(self):
        converted, _ = imp.convert_verified([
            verified_item(1, "accessible"),
            verified_item(2, "unavailable"),
        ])

        assert converted[0]["sources"][0]["link_check"] == "ok"
        assert converted[1]["sources"][0]["link_check"] == "failed"

    @pytest.mark.parametrize(
        "status",
        [None, "weird", ""],
    )
    def test_unknown_status_is_unchecked_with_warning(self, status):
        item = verified_item(1)
        item["link_status"] = status

        converted, warnings = imp.convert_verified([item])

        assert converted[0]["sources"][0]["link_check"] == "unchecked"
        assert warnings

    def test_accessible_never_creates_trust_or_review_fields(self):
        converted, _ = imp.convert_verified([
            verified_item(1, "accessible")
        ])

        source = converted[0]["sources"][0]

        forbidden = {
            "reliable",
            "supports_claim",
            "status",
            "reviewer",
            "approved",
            "reviews",
            "reviewed_at",
        }

        assert forbidden.isdisjoint(source)
        assert forbidden.isdisjoint(converted[0])

    def test_rss_source_is_not_independent_evidence(self):
        converted, _ = imp.convert_verified([
            verified_item(1)
        ])

        source = converted[0]["sources"][0]

        assert source["source_type"] == "rss_discovery"
        assert "RSS keşif kaydı" in source["claim_supported"]
        assert "bağımsız kanıt değildir" in source["claim_supported"]

    def test_independent_source_is_marked_as_candidate(self):
        converted, _ = imp.convert_verified([
            verified_item(
                1,
                independent_sources=[
                    {
                        "url": "https://bbc.example/story/1",
                        "publisher": "BBC",
                        "claim_supported": (
                            "Olayın gerçekleştiğini doğrulayan "
                            "haber metni"
                        ),
                        "link_status": "accessible",
                    }
                ],
            )
        ])

        independent = converted[0]["sources"][1]

        assert independent["source_type"] == "independent_candidate"
        assert independent["publisher"] == "BBC"
        assert independent["link_check"] == "ok"

    def test_publisher_from_source_field_else_host_without_www(self):
        first, _ = imp.convert_verified([
            verified_item(1, source="Reuters")
        ])

        second, _ = imp.convert_verified([
            {
                "title": "x y z",
                "link": "https://www.bbc.co.uk/n/1",
                "link_status": "accessible",
            }
        ])

        assert first[0]["sources"][0]["publisher"] == "Reuters"
        assert second[0]["sources"][0]["publisher"] == "bbc.co.uk"

    def test_ids_stable_and_unique(self):
        first, _ = imp.convert_verified([
            verified_item(1),
            verified_item(2),
        ])

        second, _ = imp.convert_verified([
            verified_item(1),
            verified_item(2),
        ])

        ids_first = [topic["id"] for topic in first]
        ids_second = [topic["id"] for topic in second]

        assert ids_first == ids_second
        assert len(set(ids_first)) == 2
        assert ids_first[0].startswith("t")

    def test_duplicate_links_deduped(self):
        converted, warnings = imp.convert_verified([
            verified_item(1),
            verified_item(1),
        ])

        assert len(converted) == 1
        assert any("tekrar" in warning for warning in warnings)

    def test_missing_link_keeps_topic_without_sources(self):
        converted, warnings = imp.convert_verified([
            {
                "title": "Linksiz konu",
                "link": "",
            }
        ])

        assert converted[0]["sources"] == []
        assert warnings

    def test_non_dict_skipped(self):
        converted, warnings = imp.convert_verified([
            "x",
            verified_item(1),
        ])

        assert len(converted) == 1
        assert warnings

    def test_summary_passthrough(self):
        converted, _ = imp.convert_verified([
            verified_item(1, summary="kısa özet")
        ])

        assert converted[0]["summary"] == "kısa özet"


class TestExtras:

    IDS = {"tabc123", "tdef456"}

    def test_parse_ok(self):
        extras, errors = imp.parse_extra_sources(
            "# yorum\n\n"
            "tabc123 | BBC | https://bbc.example/x | iddia metni burada\n",
            self.IDS,
        )

        assert errors == []
        assert extras[0][0] == "tabc123"
        assert extras[0][1]["link_check"] == "unchecked"
        assert extras[0][1]["source_type"] == "independent_candidate"

    def test_id_case_insensitive(self):
        extras, errors = imp.parse_extra_sources(
            "TABC123 | BBC | https://b.example | iddia metni burada",
            self.IDS,
        )

        assert errors == []
        assert extras[0][0] == "tabc123"

    def test_claim_may_contain_pipe(self):
        extras, _ = imp.parse_extra_sources(
            "tabc123 | BBC | https://b.example | a | b iddia",
            self.IDS,
        )

        assert extras[0][1]["claim_supported"] == "a | b iddia"

    @pytest.mark.parametrize(
        "line",
        [
            "tabc123 | BBC | https://b.example",
            "tzzz999 | BBC | https://b.example | iddia metni burada",
            "tabc123 |  | https://b.example | iddia metni burada",
            "tabc123 | BBC | ftp://b.example | iddia metni burada",
            "tabc123 | BBC | file:///etc/passwd | iddia metni burada",
            "tabc123 | BBC | https://b.example | kısa",
        ],
    )
    def test_bad_lines(self, line):
        extras, errors = imp.parse_extra_sources(
            line,
            self.IDS,
        )

        assert extras == []
        assert len(errors) == 1

    def test_duplicate_url_rejected(self):
        converted, _ = imp.convert_verified([
            verified_item(1)
        ])

        url = converted[0]["sources"][0]["url"]

        errors = imp.merge_extras(
            converted,
            [
                (
                    converted[0]["id"],
                    {
                        "url": url + "/",
                        "publisher": "X",
                        "claim_supported": "iddia metni burada",
                        "link_check": "unchecked",
                        "source_type": "independent_candidate",
                    },
                )
            ],
        )

        assert errors
        assert len(converted[0]["sources"]) == 1


class TestLinkChecking:

    def test_only_unchecked_probed_and_verify_results_never_overwritten(self):
        data = [
            {
                "id": "t1",
                "title": "",
                "summary": "",
                "sources": [
                    {
                        "url": "https://a.example",
                        "link_check": "ok",
                    },
                    {
                        "url": "https://b.example",
                        "link_check": "failed",
                    },
                    {
                        "url": "https://c.example",
                        "link_check": "unchecked",
                    },
                    {
                        "url": "https://d.example",
                        "link_check": "unchecked",
                    },
                ],
            }
        ]

        probed = []

        def fake(url):
            probed.append(url)
            return url.startswith("https://c")

        count = imp.check_unchecked_links(
            data,
            fake,
            "2026-11-10T09:00:00",
        )

        sources = data[0]["sources"]

        assert count == 2
        assert probed == [
            "https://c.example",
            "https://d.example",
        ]
        assert [
            source["link_check"]
            for source in sources
        ] == ["ok", "failed", "ok", "failed"]

    def test_probe_rejects_non_http(self):
        assert imp.probe_link("file:///etc/passwd") is False
        assert imp.probe_link("") is False


class TestBuildPackage:

    def items(self, count=10):
        return [
            verified_item(index)
            for index in range(1, count + 1)
        ]

    def test_roundtrip_through_load_topics(self, tmp_path, criteria):
        package, _, errors = imp.build_package(self.items())

        assert errors == []

        path = tmp_path / "topics.json"
        path.write_text(
            json.dumps(package),
            encoding="utf-8",
        )

        loaded = ts.load_topics(path, criteria)

        assert len(loaded) == 10
        assert loaded[0].sources[0].link_check == "ok"

    @pytest.mark.parametrize("count", [1, 5, 10, 18, 25])
    def test_variable_topic_counts_are_not_limited(self, count):
        package, _, errors = imp.build_package(
            self.items(count)
        )

        assert errors == []
        assert package is not None
        assert len(package["topics"]) == count

    def test_link_open_alone_never_clears_a_topic(
        self,
        tmp_path,
        criteria,
    ):
        package, _, _ = imp.build_package(self.items())

        for topic in package["topics"]:
            topic["sources"].append({
                "url": f"https://b.example/{topic['id']}",
                "publisher": "Başka Yayıncı",
                "claim_supported": "aynı iddiayı destekler",
                "link_check": "ok",
                "source_type": "independent_candidate",
            })

        path = tmp_path / "topics.json"
        path.write_text(
            json.dumps(package),
            encoding="utf-8",
        )

        for topic in ts.load_topics(path, criteria):
            assert all(
                source.link_check == "ok"
                for source in topic.sources
            )

            check = ts.final_source_check(
                topic,
                [],
                criteria,
            )

            assert check.status == ts.FINAL_AWAITING
            assert not check.selectable

    def test_extra_errors_block_package(self):
        package, _, errors = imp.build_package(
            self.items(),
            "tyok | A | https://a.example | iddia metni burada",
        )

        assert package is None
        assert errors

    def test_extras_are_merged_unchecked_then_probed(self):
        base, _, _ = imp.build_package(self.items(2))
        topic_id = base["topics"][0]["id"]

        extra_text = (
            f"{topic_id} | Başka Yayıncı | "
            "https://baska.example/x | aynı iddiayı destekler"
        )

        package, _, errors = imp.build_package(
            self.items(2),
            extra_text,
            prober=lambda url: True,
            now="2026-11-10T09:00:00",
        )

        extra = package["topics"][0]["sources"][1]

        assert errors == []
        assert extra["link_check"] == "ok"
        assert extra["link_checked_at"] == "2026-11-10T09:00:00"
        assert extra["source_type"] == "independent_candidate"
        assert package["topics"][0]["sources"][0]["link_check"] == "ok"


class TestImportMain:

    def test_end_to_end(self, tmp_path):
        verified_path = tmp_path / "verified_topics.json"

        verified_path.write_text(
            json.dumps([
                verified_item(index)
                for index in range(1, 11)
            ]),
            encoding="utf-8",
        )

        output = tmp_path / "out" / "topics.json"

        result = imp.main([
            "--input",
            str(verified_path),
            "--extras",
            str(tmp_path / "none.txt"),
            "--output",
            str(output),
        ])

        assert result == 0
        assert len(
            json.loads(
                output.read_text(encoding="utf-8")
            )["topics"]
        ) == 10

    def test_extras_error_writes_nothing(self, tmp_path):
        verified_path = tmp_path / "v.json"

        verified_path.write_text(
            json.dumps([verified_item(1)]),
            encoding="utf-8",
        )

        extras_path = tmp_path / "e.txt"
        extras_path.write_text(
            "tyok | A | https://a.example | iddia metni burada",
            encoding="utf-8",
        )

        output = tmp_path / "topics.json"

        result = imp.main([
            "--input",
            str(verified_path),
            "--extras",
            str(extras_path),
            "--output",
            str(output),
        ])

        assert result == 1
        assert not output.exists()

    def test_missing_input(self, tmp_path):
        result = imp.main([
            "--input",
            str(tmp_path / "x.json"),
            "--output",
            str(tmp_path / "o.json"),
        ])

        assert result == 1

    def test_check_links_uses_injected_prober(self, tmp_path):
        verified_path = tmp_path / "v.json"

        verified_path.write_text(
            json.dumps([verified_item(1)]),
            encoding="utf-8",
        )

        base, _, _ = imp.build_package([
            verified_item(1)
        ])

        extras_path = tmp_path / "e.txt"
        extras_path.write_text(
            f"{base['topics'][0]['id']} | Y | "
            "https://y.example/1 | aynı iddiayı destekler",
            encoding="utf-8",
        )

        output = tmp_path / "topics.json"

        result = imp.main(
            [
                "--input",
                str(verified_path),
                "--extras",
                str(extras_path),
                "--output",
                str(output),
                "--check-links",
            ],
            prober=lambda url: False,
        )

        assert result == 0

        sources = json.loads(
            output.read_text(encoding="utf-8")
        )["topics"][0]["sources"]

        assert [
            source["link_check"]
            for source in sources
        ] == ["ok", "failed"]

    def test_invalid_schema_returns_error_and_preserves_output(
        self,
        tmp_path,
        monkeypatch,
    ):
        verified_path = tmp_path / "v.json"

        verified_path.write_text(
            json.dumps([verified_item(1)]),
            encoding="utf-8",
        )

        output = tmp_path / "topics.json"
        original_content = '{"existing": true}\n'
        output.write_text(
            original_content,
            encoding="utf-8",
        )

        def fail_validation(package, path):
            raise ts.SchemaError("test schema failure")

        monkeypatch.setattr(
            imp,
            "_validate_package",
            fail_validation,
        )

        result = imp.main([
            "--input",
            str(verified_path),
            "--extras",
            str(tmp_path / "none.txt"),
            "--output",
            str(output),
        ])

        assert result == 1
        assert output.read_text(encoding="utf-8") == original_content


# ============================================================ build_review_report

class TestReport:

    def render(
        self,
        topics,
        criteria,
        reviews=(),
        evals=None,
    ):
        return report_mod.render_report(
            topics,
            criteria,
            list(reviews),
            evals,
            "2026-11-10",
        )

    def approved(self, topic, source, note=NOTE):
        return {
            "topic_id": topic.id,
            "url": source.url,
            "status": "approved",
            "reviewer": "Cenk",
            "reviewed_at": "2026-11-10",
            "note": note,
        }

    def test_shows_codes_publisher_url_claim(self, topics, criteria):
        text = self.render(topics, criteria)
        source = topics[2].sources[1]

        assert "T03.2 · Pub B" in text
        assert source.url in text
        assert source.claim_supported in text
        assert "T10.3" in text
        assert text.count("### T") == 30

    def test_states_link_is_not_trust(self, topics, criteria):
        text = self.render(topics, criteria)

        assert "güvenilirlik veya iddia kanıtı değildir" in text
        assert "**göstermez**" in text

    def test_accessible_link_alone_shows_pending_decision(
        self,
        topics,
        criteria,
    ):
        text = self.render(topics, criteria)

        assert "ONAYLI" not in text
        assert "REDDEDİLDİ" not in text
        assert text.count("📝 Editör kararı: BEKLİYOR") == 30

    def test_failed_link_hint(self, topics, criteria):
        assert (
            "bağlantı açılana kadar onaylanamaz"
            in self.render(topics, criteria)
        )

    def test_approved_shows_reviewer_date_note(
        self,
        topics,
        criteria,
    ):
        topic = topics[0]
        text = self.render(
            topics,
            criteria,
            [self.approved(topic, topic.sources[0])],
        )

        assert "ONAYLI — Cenk, 2026-11-10" in text
        assert NOTE in text

    def test_topic_status_awaiting_then_cleared(
        self,
        topics,
        criteria,
    ):
        topic = topics[0]

        one = self.render(
            topics,
            criteria,
            [self.approved(topic, topic.sources[0])],
        )

        assert "ONAYLI — Cenk, 2026-11-10" in one
        assert "kaynak şartı sağlandı" not in one

        two = self.render(
            topics,
            criteria,
            [
                self.approved(topic, topic.sources[0]),
                self.approved(topic, topic.sources[1]),
            ],
        )

        assert "✅ kaynak şartı sağlandı" in two

    def test_model_opinion_labelled_not_approval(
        self,
        topics,
        criteria,
    ):
        topic = topics[0]

        evaluations = {
            "claude": {
                "evaluations": [
                    {
                        "topic_id": topic.id,
                        "source_assessments": [
                            {
                                "url": topic.sources[0].url,
                                "reliable": True,
                                "supports_claim": False,
                            }
                        ],
                    }
                ]
            }
        }

        text = self.render(
            topics,
            criteria,
            evals=evaluations,
        )

        assert (
            "Model görüşü (onay değildir): Claude: "
            "güvenilir ✔, iddiayı destekliyor ✖"
        ) in text
        assert "ONAYLI" not in text

    def test_malformed_evaluations_ignored(self, topics, criteria):
        text = self.render(
            topics,
            criteria,
            evals={
                "claude": "bozuk",
                "chatgpt": {"evaluations": [1, None]},
            },
        )

        assert "Model görüşü" not in text

    def test_topic_without_sources(self, criteria):
        empty_topics = [
            ts.Topic(f"t{i}", f"K{i}", "", ())
            for i in range(10)
        ]

        text = report_mod.render_report(
            empty_topics,
            criteria,
            [],
            None,
            "",
        )

        assert "kaynağı yok" in text
        assert "⛔ veto" in text


class TestDecisionsTemplate:

    def test_all_sources_default_to_bekle(self, topics):
        text = report_mod.render_decisions_template(
            topics,
            [],
            rio.package_hash(topics),
            "2026-11-10",
        )

        lines = [
            line
            for line in text.splitlines()
            if line.startswith("T")
        ]

        assert len(lines) == 30
        assert all(
            " bekle |" in line or line.endswith(" bekle |")
            for line in lines
        )

        assert (
            f"rapor: {rio.package_hash(topics)}"
            in text
        )

    def test_template_parses_cleanly(self, topics):
        text = report_mod.render_decisions_template(
            topics,
            [],
            rio.package_hash(topics),
            "2026-11-10",
        )

        parsed = rio.parse_decisions(
            text,
            set(rio.source_codes(topics)),
        )

        assert parsed.errors == []
        assert len(parsed.decisions) == 30

    def test_existing_reviews_prefilled(self, topics):
        topic = topics[0]

        review = {
            "topic_id": topic.id,
            "url": topic.sources[0].url,
            "status": "approved",
            "reviewer": "Ali",
            "reviewed_at": "2026-10-01",
            "note": NOTE,
        }

        text = report_mod.render_decisions_template(
            topics,
            [review],
            rio.package_hash(topics),
            "2026-11-10",
        )

        assert f"T01.1 onay | {NOTE}" in text

    def test_template_json_is_valid_and_all_pending(
        self,
        topics,
        criteria,
    ):
        document = report_mod.render_template_json(
            topics,
            rio.package_hash(topics),
        )

        assert ts.validate_source_reviews(
            document,
            criteria,
            topics,
        ) == []

        assert {
            review["status"]
            for review in document["reviews"]
        } == {"pending"}

        assert len(document["reviews"]) == 30

    def test_install_template_created_kept_replaced(self, tmp_path):
        path = tmp_path / "d" / "review_decisions.txt"

        assert report_mod.install_template(
            path,
            "rapor: aaa111\n",
            "aaa111",
        ) == "created"

        path.write_text(
            "editör: Cenk\n"
            "rapor: aaa111\n"
            "T01.1 onay | benim notum burada\n",
            encoding="utf-8",
        )

        assert report_mod.install_template(
            path,
            "rapor: aaa111\nYENI\n",
            "aaa111",
        ) == "kept"

        assert "benim notum" in path.read_text(encoding="utf-8")

        assert report_mod.install_template(
            path,
            "rapor: bbb222\nYENI\n",
            "bbb222",
        ) == "replaced"

        assert "YENI" in path.read_text(encoding="utf-8")


class TestReportMain:

    def write_topics(self, tmp_path, topics):
        path = tmp_path / "topics.json"

        path.write_text(
            json.dumps(topics_json(topics)),
            encoding="utf-8",
        )

        return path

    def test_writes_three_outputs(self, tmp_path, topics):
        path = self.write_topics(tmp_path, topics)
        output = tmp_path / "out"

        result = report_mod.main([
            "--topics",
            str(path),
            "--reviews",
            str(tmp_path / "none.json"),
            "--evaluations-dir",
            str(tmp_path / "nox"),
            "--out-dir",
            str(output),
            "--today",
            "2026-11-10",
        ])

        assert result == 0

        assert {
            file.name
            for file in output.iterdir()
        } == {
            "source_review_report.md",
            "review_decisions.txt",
            "source_review_template.json",
        }

    def test_invalid_existing_reviews_stop(self, tmp_path, topics):
        path = self.write_topics(tmp_path, topics)
        bad = tmp_path / "r.json"

        bad.write_text(
            json.dumps({
                "schema_version": "0",
                "reviews": [],
            }),
            encoding="utf-8",
        )

        assert report_mod.main([
            "--topics",
            str(path),
            "--reviews",
            str(bad),
            "--out-dir",
            str(tmp_path / "o"),
        ]) == 1

    def test_variable_topic_count_is_allowed(self, tmp_path, topics):
        path = self.write_topics(tmp_path, topics[:5])
        output = tmp_path / "out"

        result = report_mod.main([
            "--topics",
            str(path),
            "--out-dir",
            str(output),
        ])

        assert result == 0
        assert (output / "source_review_report.md").exists()


# ======================================================= apply_review_decisions

class TestApply:

    def run(
        self,
        topics,
        criteria,
        lines,
        existing=None,
        **kwargs,
    ):
        return apply_mod.apply_decisions(
            topics,
            criteria,
            existing,
            decision_text(topics, lines, **kwargs),
            "2026-11-10",
        )

    def test_two_approvals_clear_a_topic(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            [
                f"T01.1 onay | {NOTE}",
                f"T01.2 onay | {NOTE}",
            ],
        )

        assert result.errors == []
        assert result.checks[0].status == ts.FINAL_CLEARED
        assert result.checks[0].selectable
        assert result.doc["reviews"][0]["reviewer"] == "Cenk"
        assert result.doc["report_hash"] == rio.package_hash(topics)

    def test_one_approval_does_not_clear_topic(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            [f"T01.1 onay | {NOTE}"],
        )

        assert result.checks[0].status == ts.FINAL_AWAITING
        assert not result.checks[0].selectable
        assert result.checks[0].approved_independent == 1

    def test_stale_report_hash_rejected(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            [f"T01.1 onay | {NOTE}"],
            rhash="000000",
        )

        assert result.doc is None
        assert any(
            "eski bir rapora" in error
            for error in result.errors
        )

    def test_missing_report_line_rejected(self, topics, criteria):
        text = (
            "editör: Cenk\n"
            f"T01.1 onay | {NOTE}"
        )

        result = apply_mod.apply_decisions(
            topics,
            criteria,
            None,
            text,
            "2026-11-10",
        )

        assert result.doc is None
        assert any(
            "'rapor:' satırı yok" in error
            for error in result.errors
        )

    def test_missing_editor_rejected(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            [f"T01.1 onay | {NOTE}"],
            editor="",
        )

        assert result.doc is None
        assert any(
            "editör" in error
            for error in result.errors
        )

    def test_note_required(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            ["T01.1 onay |"],
        )

        assert result.doc is None
        assert any(
            "editör notu" in error
            for error in result.errors
        )

    def test_cannot_approve_source_whose_link_failed(
        self,
        topics,
        criteria,
    ):
        result = self.run(
            topics,
            criteria,
            [f"T01.3 onay | {NOTE}"],
        )

        assert result.doc is None
        assert any(
            "onaylanamaz" in error
            for error in result.errors
        )

    def test_can_reject_source_whose_link_failed(
        self,
        topics,
        criteria,
    ):
        result = self.run(
            topics,
            criteria,
            [
                "T01.3 ret | "
                "Bağlantı açılmıyor, doğrulanamadı"
            ],
        )

        assert result.errors == []
        assert result.doc is not None

        rejected = [
            review
            for review in result.doc["reviews"]
            if review["url"] == ts.normalize_url(
                topics[0].sources[2].url
            )
        ]

        assert len(rejected) == 1
        assert rejected[0]["status"] == "rejected"

    def test_parse_errors_block_everything(self, topics, criteria):
        result = self.run(
            topics,
            criteria,
            [
                f"T01.1 onay | {NOTE}",
                "T99.9 onay | x",
            ],
        )

        assert result.doc is None
        assert any(
            "bilinmeyen kod" in error
            for error in result.errors
        )

    def test_idempotent(self, topics, criteria):
        lines = [
            f"T01.1 onay | {NOTE}",
            "T01.2 ret | İddia kaynakta geçmiyor",
        ]

        first = self.run(topics, criteria, lines)

        second = self.run(
            topics,
            criteria,
            lines,
            existing=first.doc,
            editor="Başka Editör",
            day="2026-12-01",
        )

        assert second.doc["reviews"] == first.doc["reviews"]
        assert second.changes == []

    def test_untouched_generated_template_changes_nothing(
        self,
        topics,
        criteria,
    ):
        first = self.run(
            topics,
            criteria,
            [f"T01.1 onay | {NOTE}"],
        )

        template = report_mod.render_decisions_template(
            topics,
            first.doc["reviews"],
            rio.package_hash(topics),
            "2026-11-10",
        )

        again = apply_mod.apply_decisions(
            topics,
            criteria,
            first.doc,
            template,
            "2026-11-10",
        )

        assert again.errors == []
        assert again.changes == []
        assert again.doc["reviews"] == first.doc["reviews"]

    def test_bekle_resets_review(self, topics, criteria):
        first = self.run(
            topics,
            criteria,
            [f"T01.1 onay | {NOTE}"],
        )

        result = self.run(
            topics,
            criteria,
            ["T01.1 bekle |"],
            existing=first.doc,
        )

        assert result.doc["reviews"] == []
        assert result.checks[0].approved_independent == 0

    def test_orphan_reviews_dropped_with_warning(
        self,
        topics,
        criteria,
    ):
        stale = {
            "topic_id": "t99",
            "url": "https://x.example",
            "status": "approved",
            "reviewer": "Ali",
            "reviewed_at": "2026-10-01",
            "note": NOTE,
        }

        result = self.run(
            topics,
            criteria,
            ["T01.1 bekle |"],
            existing={"reviews": [stale]},
        )

        assert result.errors == []
        assert result.doc["reviews"] == []
        assert any(
            "atıldı" in warning
            for warning in result.warnings
        )

    def test_same_publisher_approved_twice_still_one(self, criteria):
        topic_list = [
            ts.Topic(
                f"t{i}",
                f"K{i}",
                "",
                (
                    mk_source(i, "Pub A"),
                    ts.Source(
                        f"https://other{i}.example/1",
                        "pub a",
                        "iddia metni burada",
                        "ok",
                        source_type="independent_candidate",
                    ),
                ),
            )
            for i in range(10)
        ]

        result = apply_mod.apply_decisions(
            topic_list,
            criteria,
            None,
            decision_text(
                topic_list,
                [
                    f"T01.1 onay | {NOTE}",
                    f"T01.2 onay | {NOTE}",
                ],
            ),
            "2026-11-10",
        )

        assert result.checks[0].approved_independent == 1
        assert not result.checks[0].selectable
        assert result.checks[0].status == ts.FINAL_VETO

    def test_date_defaults_to_today(self, topics, criteria):
        text = (
            f"rapor: {rio.package_hash(topics)}\n"
            "editör: Cenk\n"
            f"T01.1 onay | {NOTE}\n"
        )

        result = apply_mod.apply_decisions(
            topics,
            criteria,
            None,
            text,
            "2026-11-11",
        )

        assert result.doc["reviews"][0]["reviewed_at"] == "2026-11-11"


class TestApplyMain:

    def setup_files(self, tmp_path, topics, lines):
        topics_path = tmp_path / "topics.json"

        topics_path.write_text(
            json.dumps(topics_json(topics)),
            encoding="utf-8",
        )

        decisions_path = tmp_path / "review_decisions.txt"

        decisions_path.write_text(
            decision_text(topics, lines),
            encoding="utf-8",
        )

        reviews_path = tmp_path / "source_review.json"

        return topics_path, decisions_path, reviews_path

    def argv(self, topics_path, decisions_path, reviews_path, *extra):
        return [
            "--topics",
            str(topics_path),
            "--decisions",
            str(decisions_path),
            "--reviews",
            str(reviews_path),
            "--today",
            "2026-11-10",
            *extra,
        ]

    def test_writes_file_and_backup_on_second_run(
        self,
        tmp_path,
        topics,
    ):
        topics_path, decisions_path, reviews_path = self.setup_files(
            tmp_path,
            topics,
            [f"T01.1 onay | {NOTE}"],
        )

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 0

        saved = json.loads(
            reviews_path.read_text(encoding="utf-8")
        )

        assert saved["reviews"][0]["status"] == "approved"
        assert not (
            tmp_path / "source_review.bak.json"
        ).exists()

        decisions_path.write_text(
            decision_text(
                topics,
                [
                    f"T01.1 onay | {NOTE}",
                    f"T01.2 onay | {NOTE}",
                ],
            ),
            encoding="utf-8",
        )

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 0

        backup = json.loads(
            (
                tmp_path / "source_review.bak.json"
            ).read_text(encoding="utf-8")
        )

        current = json.loads(
            reviews_path.read_text(encoding="utf-8")
        )

        assert len(backup["reviews"]) == 1
        assert len(current["reviews"]) == 2

    def test_dry_run_writes_nothing(self, tmp_path, topics):
        topics_path, decisions_path, reviews_path = self.setup_files(
            tmp_path,
            topics,
            [f"T01.1 onay | {NOTE}"],
        )

        result = apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
                "--dry-run",
            )
        )

        assert result == 0
        assert not reviews_path.exists()

    def test_errors_leave_existing_file_untouched(
        self,
        tmp_path,
        topics,
    ):
        topics_path, decisions_path, reviews_path = self.setup_files(
            tmp_path,
            topics,
            [f"T01.1 onay | {NOTE}"],
        )

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 0

        before = reviews_path.read_text(encoding="utf-8")

        decisions_path.write_text(
            decision_text(
                topics,
                ["T01.2 onay |"],
            ),
            encoding="utf-8",
        )

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 1

        assert reviews_path.read_text(encoding="utf-8") == before
        assert not (
            tmp_path / "source_review.bak.json"
        ).exists()

    def test_missing_decisions_file(self, tmp_path, topics):
        topics_path, decisions_path, reviews_path = self.setup_files(
            tmp_path,
            topics,
            [],
        )

        decisions_path.unlink()

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 1

    def test_corrupt_existing_reviews(self, tmp_path, topics):
        topics_path, decisions_path, reviews_path = self.setup_files(
            tmp_path,
            topics,
            [f"T01.1 onay | {NOTE}"],
        )

        reviews_path.write_text(
            "{bozuk",
            encoding="utf-8",
        )

        assert apply_mod.main(
            self.argv(
                topics_path,
                decisions_path,
                reviews_path,
            )
        ) == 1


# ====================================================== source type security

class TestSourceTypeSecurity:

    def test_loader_preserves_rss_source_type(self, tmp_path, criteria):
        document = {
            "schema_version": ts.SCHEMA_VERSION,
            "topics": [{
                "id": "rss1",
                "title": "RSS konu",
                "summary": "",
                "sources": [{
                    "url": "https://rss.example/story",
                    "publisher": "RSS Publisher",
                    "claim_supported": "RSS keşif kaydıdır, kanıt değildir",
                    "link_check": "ok",
                    "source_type": "rss_discovery",
                }],
            }],
        }
        path = tmp_path / "topics.json"
        path.write_text(json.dumps(document), encoding="utf-8")

        loaded = ts.load_topics(path, criteria)

        assert loaded[0].sources[0].source_type == "rss_discovery"

    def test_missing_source_type_defaults_to_unclassified(self, tmp_path, criteria):
        document = {
            "schema_version": ts.SCHEMA_VERSION,
            "topics": [{
                "id": "legacy1",
                "title": "Eski kayıt",
                "summary": "",
                "sources": [{
                    "url": "https://legacy.example/story",
                    "publisher": "Legacy Publisher",
                    "claim_supported": "Eski kaynak türü alanı bulunmuyor",
                    "link_check": "ok",
                }],
            }],
        }
        path = tmp_path / "topics.json"
        path.write_text(json.dumps(document), encoding="utf-8")

        loaded = ts.load_topics(path, criteria)

        assert loaded[0].sources[0].source_type == "unclassified"

    def test_approved_rss_review_is_rejected(self, topics, criteria):
        rss = ts.Source(
            "https://rss-only.example/story",
            "RSS Publisher",
            "RSS kaydı temel iddiayı tek başına doğrulamaz",
            "ok",
            source_type="rss_discovery",
        )
        topic = ts.Topic("rss-topic", "RSS konu", "", (rss,))
        review_doc = {
            "reviews": [{
                "topic_id": topic.id,
                "url": rss.url,
                "status": "approved",
                "reviewer": "Cenk",
                "reviewed_at": "2026-11-30",
                "note": "Editör notu yeterince uzun",
            }],
        }

        errors = ts.validate_source_reviews(review_doc, criteria, [topic])

        assert any("bağımsız kanıt olarak onaylanamaz" in e for e in errors)

    def test_final_check_never_counts_rss_as_independent(self, criteria):
        rss = ts.Source(
            "https://rss-only.example/story",
            "RSS Publisher",
            "RSS kaydı temel iddiayı tek başına doğrulamaz",
            "ok",
            source_type="rss_discovery",
        )
        topic = ts.Topic("rss-topic", "RSS konu", "", (rss,))
        review = {
            "topic_id": topic.id,
            "url": rss.url,
            "status": "approved",
            "reviewer": "Cenk",
            "reviewed_at": "2026-11-30",
            "note": "Editör notu yeterince uzun",
        }

        check = ts.final_source_check(topic, [review], criteria)

        assert not check.selectable
        assert check.approved_independent == 0
        assert check.status == ts.FINAL_VETO

    def test_apply_rejects_rss_approval(self, criteria):
        rss = ts.Source(
            "https://rss-only.example/story",
            "RSS Publisher",
            "RSS kaydı temel iddiayı tek başına doğrulamaz",
            "ok",
            source_type="rss_discovery",
        )
        topic = ts.Topic("rss-topic", "RSS konu", "", (rss,))
        decision = decision_text(
            [topic],
            [f"T01.1 onay | {NOTE}"],
        )

        result = apply_mod.apply_decisions(
            [topic], criteria, None, decision, "2026-11-30"
        )

        assert result.doc is None
        assert any("rss_discovery" in error for error in result.errors)

    def test_independent_candidate_can_be_approved(self, criteria):
        source = ts.Source(
            "https://independent.example/story",
            "Independent Publisher",
            "Kaynağın temel iddiayı destekleyen açıklaması",
            "ok",
            source_type="independent_candidate",
        )
        topic = ts.Topic("ind-topic", "Bağımsız konu", "", (source,))
        decision = decision_text(
            [topic],
            [f"T01.1 onay | {NOTE}"],
        )

        result = apply_mod.apply_decisions(
            [topic], criteria, None, decision, "2026-11-30"
        )

        assert result.errors == []
        assert result.doc is not None
        assert not result.checks[0].selectable
        assert result.checks[0].status == ts.FINAL_VETO

    def test_report_labels_rss_as_discovery_not_evidence(self, criteria):
        source = ts.Source(
            "https://rss-only.example/story",
            "RSS Publisher",
            "RSS kaydı temel iddiayı tek başına doğrulamaz",
            "ok",
            source_type="rss_discovery",
        )
        topic = ts.Topic("rss-topic", "RSS konu", "", (source,))

        report = report_mod.render_report([topic], criteria)

        assert "RSS keşif kaydı — kanıt değildir" in report
