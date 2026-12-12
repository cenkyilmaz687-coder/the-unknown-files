import argparse
import json
import re
from pathlib import Path

NON_SPOKEN = re.compile(r"\[[^\]]*\]")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

def extract_narration(markdown):
    paragraphs = []
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("|") or re.match(r"^\\*\\*[^*]+\\*\\*:", line):
            continue
        line = NON_SPOKEN.sub(" ", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            paragraphs.append(line)
    return "\n\n".join(paragraphs)

def split_long_sentence(sentence, max_chars=82):
    chunks, current = [], ""
    for word in sentence.split():
        candidate = (current + " " + word).strip()
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = word
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks

def build_draft(markdown, language, max_chars=82):
    if language not in {"tr", "en"}:
        raise ValueError("language must be tr or en")
    cues = []
    for p_index, paragraph in enumerate(extract_narration(markdown).split("\n\n"), 1):
        sentences = [s.strip() for s in SENTENCE_END.split(paragraph) if s.strip()]
        for s_index, sentence in enumerate(sentences, 1):
            for c_index, chunk in enumerate(split_long_sentence(sentence, max_chars), 1):
                cues.append({
                    "draft_id": f"P{p_index:03d}-S{s_index:03d}-C{c_index:02d}",
                    "text": chunk,
                    "start_sec": None,
                    "end_sec": None,
                    "timing_status": "unresolved_until_final_narration",
                    "translation_review": "required"
                })
    return {
        "language": language,
        "source_type": "script_text_draft_not_final_subtitles",
        "cue_count": len(cues),
        "timing_status": "unresolved",
        "cues": cues
    }

def main():
    parser = argparse.ArgumentParser(description="Create untimed subtitle text drafts")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--language", choices=("tr", "en"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        draft = build_draft(args.input.read_text(encoding="utf-8"), args.language)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Subtitle draft blocked: {exc}\n")
    print(f"Created {draft['cue_count']} untimed draft cues: {args.out}")
    print("Final SRT timing and translation review are still required.")

if __name__ == "__main__":
    main()
