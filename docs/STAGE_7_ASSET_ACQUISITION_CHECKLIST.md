# Stage 7 — asset acquisition and exact-file clearance

**Current status:** All three storyboards, shot lists and bilingual visual briefs exist. No visual asset is presumed acquired or cleared.

## Acquisition sequence

1. Work from the topic's `storyboard/shot_list.csv`; acquire only assets tied to a specific shot ID.
2. Prefer original explanatory graphics from verified source data, then exact-file public-domain or openly licensed primary-source material, then clearly illustrative free stock. Use AI illustration only where it cannot be confused with evidence.
3. Save the exact asset file and its exact source page. Preserve the creator, title, licence/version, access date, licence evidence and required attribution.
4. Check commercial use and modification permissions separately. A free download, search thumbnail, general website terms or an institutional logo does not clear the file.
5. Record every candidate in `assets/rights_register.json`. Leave uncertain items as `unverified`; never promote them to `cleared` based on assumption.
6. Run the shared audit:
   
   ```bash
   python 05_VIDEO_SCRIPTS/long_form/rights_audit.py 05_VIDEO_SCRIPTS/long_form/production_briefs/<topic_id>/assets/rights_register.json
   ```

7. A successful structural audit is not a legal opinion. A human must inspect the exact source and evidence before setting `review_status=cleared`.

## Factual safeguards

- Wallaby: no fabricated fossil, excavation image, boat design, route or human activity presented as authentic.
- Hera/DART: no fabricated spacecraft telemetry, impact recording or mission image.
- JWST: no fabricated telescope image, spectrum, scientific data or confirmed visual depiction of an unresolved object.
- AI reconstructions must be labelled where viewers could mistake them for genuine footage or evidence.
- Maps and charts must retain their data/source references and uncertainty labels.

## Production gate

Every shot must have either a cleared asset or an explicitly approved original graphic/neutral treatment. Missing rights evidence blocks the shot from the release render. No paid library, paid generator or paid storage is authorized by this checklist.
