# THE UNKNOWN FILES — Research Automation

This folder contains the candidate discovery and source-candidate research pipeline. It does **not** make editorial decisions or approve factual claims.

## Modules

| File | Purpose | Output |
|---|---|---|
| `main.py` | Creates required working folders and writes the local project configuration | `config.json` |
| `research.py` | Loads and preserves starter/manual research ideas | `data/research_ideas.json` |
| `discover.py` | Reads configured RSS feeds, filters mystery/science/history leads and deduplicates | `data/discovered_topics.json` |
| `verify_sources.py` | Searches for source candidates, checks reachability and records uncertainty | `data/verified_topics.json`, cache |
| `research_report.py` | Builds a human-readable report of candidates and verification status | `data/research_report.md` |

## Run locally

Run commands from the repository root, in this order:

```bash
python 07_AUTOMATION/main.py
python 07_AUTOMATION/research.py
python 07_AUTOMATION/discover.py
python 07_AUTOMATION/verify_sources.py
python 07_AUTOMATION/research_report.py
```

Install the dependency first:

```bash
python -m pip install feedparser
```

Discovery and source verification require internet access. Source search may use GDELT/Bing endpoints and can be affected by rate limits, network blocks or temporary service failures. The workflow records errors rather than treating failed searches as proof that no sources exist.

## Evidence and editorial boundaries

- RSS records are discovery leads only.
- Search results are source candidates only.
- A reachable link does not establish that the publisher is reliable.
- Different domains do not automatically mean independent reporting.
- Syndication, common ownership and shared wire-service origins must be checked.
- At least one reliable source must directly support each important claim used in the script; a second independent source is not mandatory.
- Separate human source approval is not required. The AI source check must pass before production packaging.

The source-verification script intentionally does not set fact verification or editorial approval to approved automatically.

## GitHub Actions

The main workflow is `.github/workflows/run.yml`. It installs the research dependencies and chooses one of two modes. The separate `.github/workflows/test-suite.yml` workflow installs FFmpeg and runs the complete test suite:

1. **Initial discovery mode:** runs research, RSS discovery, source-candidate search, review diagnostics and shortlist preparation.
2. **Pinned evaluation mode:** when the candidate pool and ChatGPT shortlist are committed, skips fresh discovery so the same fixed package can be evaluated by both models.

The workflow packages the exact shared evaluation input for Claude. It does not call a paid model API and does not fabricate Claude's independent assessment. If both model evaluations are present, it validates consensus and builds bilingual production packs.

## Generated files

Generated data lives under `07_AUTOMATION/data/`. Review reports and source-candidate records are diagnostics, not publication approvals. The project keeps source discovery/link checks, model evaluations, production quality checks and the owner's final video selection distinct. Separate human source and topic approvals are not production gates.
