from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

REQUIRED = {"video_id", "channel", "language", "title", "views_28d"}
INTEGER_METRICS = {"views_24h", "views_7d", "views_28d", "impressions", "subscribers_gained", "likes", "comments", "shares"}
NUMERIC = {
    "views_24h", "views_7d", "views_28d", "impressions", "impressions_ctr_pct",
    "viewed_vs_swiped_away_pct", "retention_30s_pct", "avg_view_duration_seconds",
    "avg_view_percentage", "subscribers_gained", "likes", "comments", "shares",
    "production_minutes", "production_cost",
}


class AnalyticsError(ValueError):
    pass


def parse_number(value, field, row_number):
    if value is None or str(value).strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise AnalyticsError(f"Row {row_number}: {field} must be numeric")
    if number < 0:
        raise AnalyticsError(f"Row {row_number}: {field} cannot be negative")
    if field in INTEGER_METRICS and not number.is_integer():
        raise AnalyticsError(f"Row {row_number}: {field} must be a whole number")
    return int(number) if field in INTEGER_METRICS else number


def load_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        missing = REQUIRED - fields
        if missing:
            raise AnalyticsError("Missing required columns: " + ", ".join(sorted(missing)))
        rows = []
        seen = set()
        for row_number, raw in enumerate(reader, 2):
            video_id = (raw.get("video_id") or "").strip()
            if not video_id:
                raise AnalyticsError(f"Row {row_number}: video_id is required")
            if video_id in seen:
                raise AnalyticsError(f"Row {row_number}: duplicate video_id {video_id}")
            seen.add(video_id)
            row = dict(raw)
            row["video_id"] = video_id
            row["channel"] = (raw.get("channel") or "").strip()
            row["language"] = (raw.get("language") or "").strip().lower()
            row["title"] = (raw.get("title") or "").strip()
            if not row["channel"] or not row["title"]:
                raise AnalyticsError(f"Row {row_number}: channel and title are required")
            if row["language"] not in {"tr", "en"}:
                raise AnalyticsError(f"Row {row_number}: language must be tr or en")
            for field in NUMERIC:
                row[field] = parse_number(raw.get(field), field, row_number)
            if row["views_28d"] is None:
                raise AnalyticsError(f"Row {row_number}: views_28d is required")
            for pct in ("viewed_vs_swiped_away_pct", "impressions_ctr_pct", "retention_30s_pct"):
                if row[pct] is not None and row[pct] > 100:
                    raise AnalyticsError(f"Row {row_number}: {pct} cannot exceed 100")
            rows.append(row)
    if not rows:
        raise AnalyticsError("CSV contains no video rows")
    return rows


def summarize(rows: list[dict]) -> dict:
    groups = defaultdict(list)
    for row in rows:
        groups[(row["channel"], row["language"])].append(row)

    summaries = []
    for (channel, language), items in sorted(groups.items()):
        views = sum(r["views_28d"] or 0 for r in items)
        subscriber_values = [r["subscribers_gained"] for r in items if r["subscribers_gained"] is not None]
        subs = sum(subscriber_values) if subscriber_values else None
        interaction_fields = ("likes", "comments", "shares")
        has_interaction_data = any(r[field] is not None for r in items for field in interaction_fields)
        interactions = sum((r["likes"] or 0) + (r["comments"] or 0) + (r["shares"] or 0) for r in items)
        engagement_rate = (interactions / views * 100) if views and has_interaction_data else None

        retention_rows = [r for r in items if r["avg_view_percentage"] is not None]
        retention_views = sum(r["views_28d"] or 0 for r in retention_rows)
        weighted_retention_num = sum(r["avg_view_percentage"] * (r["views_28d"] or 0) for r in retention_rows)
        weighted_retention = weighted_retention_num / retention_views if retention_views else None

        retention_30_rows = [r for r in items if r["retention_30s_pct"] is not None]
        retention_30_views = sum(r["views_28d"] or 0 for r in retention_30_rows)
        weighted_30s_num = sum(r["retention_30s_pct"] * (r["views_28d"] or 0) for r in retention_30_rows)
        weighted_30s = weighted_30s_num / retention_30_views if retention_30_views else None

        viewed_values = [r["viewed_vs_swiped_away_pct"] for r in items if r["viewed_vs_swiped_away_pct"] is not None]
        avg_viewed = sum(viewed_values) / len(viewed_values) if viewed_values else None
        impression_rows = [r for r in items if r["impressions"] is not None]
        impressions = sum(r["impressions"] for r in impression_rows) if impression_rows else None
        ctr_rows = [r for r in items if r["impressions"] is not None and r["impressions_ctr_pct"] is not None]
        ctr_impressions = sum(r["impressions"] for r in ctr_rows)
        ctr_num = sum(r["impressions_ctr_pct"] * r["impressions"] for r in ctr_rows)
        weighted_ctr = ctr_num / ctr_impressions if ctr_impressions else None

        summaries.append({
            "channel": channel, "language": language, "videos": len(items),
            "views_28d": views, "subscribers_gained": subs,
            "subscribers_per_1000_views": (subs / views * 1000) if views and subs is not None else None,
            "engagement_rate_pct": engagement_rate,
            "weighted_avg_view_percentage": weighted_retention,
            "weighted_30s_retention_pct": weighted_30s,
            "avg_viewed_vs_swiped_away_pct": avg_viewed,
            "impressions": impressions, "weighted_impressions_ctr_pct": weighted_ctr,
        })
    return {"video_count": len(rows), "groups": summaries, "rows": rows}


def fmt(value, suffix=""):
    return "—" if value is None else f"{value:.1f}{suffix}"


def render_report(summary: dict) -> str:
    lines = [
        "# THE UNKNOWN FILES — YouTube Performance Report", "",
        f"Videos included: {summary['video_count']}",
        "Data source: user-provided YouTube Studio export; no estimates added.", "",
        "## Channel and language summary", "",
        "| Channel | Language | Videos | 28d views | Subs gained | Subs / 1,000 views | Weighted avg viewed | 30s retention | Impressions | Weighted CTR | Viewed vs swiped | Engagement |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g in summary["groups"]:
        lines.append("| {channel} | {language} | {videos} | {views} | {subs} | {conv} | {ret} | {ret30} | {impressions} | {ctr} | {viewed} | {eng} |".format(
            channel=g["channel"], language=g["language"], videos=g["videos"],
            views=int(g["views_28d"]), subs=("—" if g["subscribers_gained"] is None else int(g["subscribers_gained"])),
            conv=fmt(g["subscribers_per_1000_views"]), ret=fmt(g["weighted_avg_view_percentage"], "%"),
            ret30=fmt(g["weighted_30s_retention_pct"], "%"), impressions=("—" if g["impressions"] is None else int(g["impressions"])),
            ctr=fmt(g["weighted_impressions_ctr_pct"], "%"),
            viewed=fmt(g["avg_viewed_vs_swiped_away_pct"], "%"), eng=fmt(g["engagement_rate_pct"], "%")))
    lines.extend(["", "## Video-level detail", "", "| Video ID | Channel | Language | Title | 24h views | 7d views | 28d views | Avg view duration (s) | Avg viewed | 30s retention | CTR | Viewed vs swiped | Subscribers |", "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for r in summary["rows"]:
        lines.append("| {id} | {channel} | {lang} | {title} | {v24} | {v7} | {v28} | {duration} | {ret} | {ret30} | {ctr} | {viewed} | {subs} |".format(
            id=r["video_id"], channel=r["channel"], lang=r["language"], title=r["title"].replace("|", "\\|"),
            v24="—" if r["views_24h"] is None else int(r["views_24h"]),
            v7="—" if r["views_7d"] is None else int(r["views_7d"]), v28=int(r["views_28d"] or 0),
            duration=fmt(r["avg_view_duration_seconds"]), ret=fmt(r["avg_view_percentage"], "%"),
            ret30=fmt(r["retention_30s_pct"], "%"), ctr=fmt(r["impressions_ctr_pct"], "%"),
            viewed=fmt(r["viewed_vs_swiped_away_pct"], "%"),
            subs="—" if r["subscribers_gained"] is None else int(r["subscribers_gained"])))
    lines.extend([
        "", "## Interpretation rules", "",
        "- Compare Türkiye and Global channels separately; audience and language differ.",
        "- Use impressions CTR for long-form videos when supplied. Use viewed-vs-swiped for Shorts; these are different metrics and must not be substituted for each other.",
        "- Average percentage viewed may exceed 100% on Shorts due to looping; it is not capped at 100%.",
        "- Weighted average viewed percentage is weighted by 28-day views.",
        "- A single report is descriptive; do not claim a trend without comparable dated snapshots.",
        "- Do not change the content strategy based on one video alone.", ""
    ])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize standardized YouTube Studio metrics")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("08_ANALYTICS/performance_report.md"))
    args = parser.parse_args(argv)
    try:
        report = render_report(summarize(load_rows(args.input)))
    except (OSError, AnalyticsError) as exc:
        parser.exit(1, f"Analytics report blocked: {exc}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report, encoding="utf-8")
    print(f"Performance report written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
