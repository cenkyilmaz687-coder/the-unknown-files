import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analyze_performance as ap

FIELDS = ["video_id","channel","language","title","views_24h","views_7d","views_28d","impressions","impressions_ctr_pct","viewed_vs_swiped_away_pct","retention_30s_pct","avg_view_duration_seconds","avg_view_percentage","subscribers_gained","likes","comments","shares","production_minutes","production_cost"]


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def sample(video="v1", channel="TR", lang="tr", views="1000", ret="50"):
    return dict(zip(FIELDS, [video,channel,lang,"Test video","100","500",views,"1500","4.5","60","50","40","30",ret,"10","20","3","2","90","0"]))


def test_load_and_summary(tmp_path):
    p = tmp_path / "data.csv"
    write_csv(p, [sample(), sample("v2","Global","en","2000","70")])
    summary = ap.summarize(ap.load_rows(p))
    assert summary["video_count"] == 2
    assert len(summary["groups"]) == 2


def test_subscriber_conversion_engagement_ctr_and_30s_retention():
    row = {"channel":"TR","language":"tr","views_28d":1000,"impressions":2000,"impressions_ctr_pct":5,
           "subscribers_gained":10,"likes":20,"comments":3,"shares":2,"avg_view_percentage":50,
           "retention_30s_pct":40,"viewed_vs_swiped_away_pct":60}
    g = ap.summarize([row])["groups"][0]
    assert g["subscribers_per_1000_views"] == 10
    assert g["engagement_rate_pct"] == 2.5
    assert g["weighted_impressions_ctr_pct"] == 5
    assert g["weighted_30s_retention_pct"] == 40


def test_missing_required_column_rejected(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("video_id,title\nv1,Title", encoding="utf-8")
    try:
        ap.load_rows(p)
    except ap.AnalyticsError as e:
        assert "Missing required columns" in str(e)
    else:
        raise AssertionError("missing columns must fail")


def test_duplicate_video_id_rejected(tmp_path):
    p = tmp_path / "dup.csv"
    write_csv(p, [sample(), sample()])
    try:
        ap.load_rows(p)
    except ap.AnalyticsError as e:
        assert "duplicate video_id" in str(e)
    else:
        raise AssertionError("duplicate IDs must fail")


def test_negative_metric_rejected(tmp_path):
    p = tmp_path / "negative.csv"
    row = sample(); row["views_28d"] = "-2"
    write_csv(p, [row])
    try:
        ap.load_rows(p)
    except ap.AnalyticsError as e:
        assert "cannot be negative" in str(e)
    else:
        raise AssertionError("negative values must fail")


def test_shorts_average_view_percentage_can_exceed_100(tmp_path):
    p = tmp_path / "loop.csv"
    row = sample(); row["avg_view_percentage"] = "135"
    write_csv(p, [row])
    assert ap.load_rows(p)[0]["avg_view_percentage"] == 135


def test_invalid_percentages_rejected(tmp_path):
    p = tmp_path / "bad-pct.csv"
    row = sample(); row["impressions_ctr_pct"] = "101"
    write_csv(p, [row])
    try:
        ap.load_rows(p)
    except ap.AnalyticsError as e:
        assert "cannot exceed 100" in str(e)
    else:
        raise AssertionError("percentage over 100 must fail")


def test_report_does_not_claim_trends():
    row = {"channel":"TR","language":"tr","views_28d":100,"impressions":None,"impressions_ctr_pct":None,
           "retention_30s_pct":None,"subscribers_gained":1,"likes":0,"comments":0,"shares":0,
           "avg_view_percentage":50,"viewed_vs_swiped_away_pct":None,"video_id":"v1","title":"Title",
           "views_24h":None,"views_7d":None,"avg_view_duration_seconds":None}
    report = ap.render_report(ap.summarize([row]))
    assert "do not claim a trend" in report


def test_missing_retention_is_not_reported_as_zero():
    row = {"channel":"TR","language":"tr","views_28d":100,"impressions":None,"impressions_ctr_pct":None,
           "retention_30s_pct":None,"subscribers_gained":1,"likes":0,"comments":0,"shares":0,
           "avg_view_percentage":None,"viewed_vs_swiped_away_pct":None,"video_id":"v1","title":"Title",
           "views_24h":None,"views_7d":None,"avg_view_duration_seconds":None}
    g = ap.summarize([row])["groups"][0]
    assert g["weighted_avg_view_percentage"] is None
    assert g["weighted_30s_retention_pct"] is None

def test_missing_subscribers_impressions_and_engagement_remain_unknown():
    row = {"channel":"TR","language":"tr","views_28d":100,"impressions":None,"impressions_ctr_pct":None,
           "retention_30s_pct":None,"subscribers_gained":None,"likes":None,"comments":None,"shares":None,
           "avg_view_percentage":None,"viewed_vs_swiped_away_pct":None,"video_id":"v1","title":"Title",
           "views_24h":None,"views_7d":None,"avg_view_duration_seconds":None}
    g = ap.summarize([row])["groups"][0]
    assert g["subscribers_gained"] is None
    assert g["subscribers_per_1000_views"] is None
    assert g["impressions"] is None
    assert g["weighted_impressions_ctr_pct"] is None
    assert g["engagement_rate_pct"] is None

def test_blank_csv_cells_are_rejected_with_clear_error(tmp_path):
    p = tmp_path / "blank.csv"
    row = sample(); row["channel"] = ""
    write_csv(p, [row])
    try:
        ap.load_rows(p)
    except ap.AnalyticsError as e:
        assert "channel and title are required" in str(e)
    else:
        raise AssertionError("blank channel must fail")
