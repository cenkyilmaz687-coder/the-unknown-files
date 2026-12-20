import argparse
import json
import re
from pathlib import Path

NON_SPOKEN = re.compile(r"\[[^\]]*\]")
URL = re.compile(r"https?://\S+")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

def extract_narration(markdown):
    paragraphs = []
    in_sources = False
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#{1,6}\\s*(source markers?|sources?|references?|bibliography|kaynak işaretleri|kaynaklar|kaynakça)\\s*$", line, re.IGNORECASE):
            in_sources = True
            continue
        if in_sources or line.startswith("#") or line.startswith("|") or re.match(r"^\\*\\*[^*]+:\\*\\*", line):
            continue
        if re.match(r"^\\[\\s*VISUAL\\s+CUE\\s*:", line, re.IGNORECASE):
            continue
        line = NON_SPOKEN.sub(" ", line)
        line = URL.sub(" ", line)
        line = re.sub(r"\\s+", " ", line).strip()
        if line:
            paragraphs.append(line)
    return "\\n\\n".join(paragraphs)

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

def validate_draft(draft):
    errors = []
    if not isinstance(draft, dict):
        return ['Draft must be a JSON object']
    if draft.get('language') not in {'tr', 'en'}:
        errors.append('language must be tr or en')
    if draft.get('source_type') != 'script_text_draft_not_final_subtitles':
        errors.append('source_type must identify a script text draft')
    cues = draft.get('cues')
    if not isinstance(cues, list) or not cues:
        return errors + ['Draft must contain at least one cue']
    seen = set()
    for index, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            errors.append(f'Cue {index} must be an object')
            continue
        cue_id, text = cue.get('draft_id'), cue.get('text')
        if not isinstance(cue_id, str) or not cue_id or cue_id in seen:
            errors.append(f'Cue {index} has a missing or duplicate draft_id')
        if isinstance(cue_id, str):
            seen.add(cue_id)
        if not isinstance(text, str) or not text.strip():
            errors.append(f'Cue {index} has empty text')
        elif len(text) > 82:
            errors.append(f'Cue {index} exceeds the 82-character draft limit')
        if cue.get('start_sec') is not None or cue.get('end_sec') is not None:
            errors.append(f'Cue {index} must remain untimed until final narration exists')
        if cue.get('timing_status') != 'unresolved_until_final_narration':
            errors.append(f'Cue {index} has an invalid timing status')
        if cue.get('translation_review') != 'required':
            errors.append(f'Cue {index} must retain the translation review flag')
    if draft.get('cue_count') != len(cues):
        errors.append('cue_count does not match the number of cues')
    if draft.get('timing_status') != 'unresolved':
        errors.append('draft timing_status must remain unresolved')
    return errors


def main():
    parser = argparse.ArgumentParser(description="Create and validate untimed subtitle text drafts")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--language", choices=("tr", "en"), required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--validate-draft", type=Path, help="Validate an existing untimed draft JSON")
    args = parser.parse_args()
    if args.validate_draft:
        try:
            document = json.loads(args.validate_draft.read_text(encoding="utf-8"))
            errors = validate_draft(document)
            if errors:
                parser.exit(1, "Subtitle draft validation failed: " + "; ".join(errors) + chr(10))
            print(f"Subtitle draft validation passed: {args.validate_draft}")
            return
        except (OSError, json.JSONDecodeError) as exc:
            parser.exit(1, f"Subtitle draft validation blocked: {exc}" + chr(10))
    if not args.input or not args.out:
        parser.error("Use --validate-draft or both --input and --out")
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
