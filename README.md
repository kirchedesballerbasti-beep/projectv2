# x-docs-intelligence

This repository is intended to organize and engineer Markdown documentation from the openDesk documentation corpus. Source documents should remain intact; derived data must retain source provenance.

## Current repository snapshot

The original README and `SORTING-STATUS.md` describe a 41-file source mirror under `source/docs/`. The `main` tree captured on 2026-11-30 instead contains **51 Markdown files at repository root**, plus a component catalog; it does not contain the described `source/docs/` tree. Treat this as a repository-layout/provenance discrepancy, not as verified upstream mirroring. The referenced source repository was not resolvable through the connected GitHub access during this harvest.

## Data engineering

This branch adds an initial structured harvest of the existing snapshot:

- `data/raw-manifest.json` — file inventory, Git blob SHAs, sizes and raw source references.
- `data/generated/index.json` — dataset index and record totals.
- `data/generated/corpus-batch-01.jsonl` through `corpus-batch-09.jsonl` — **4,014 provenance-linked records** across 51 documents:
  - 51 document records
  - 763 heading/section records
  - 1,359 Markdown link records
  - 1,493 table rows
  - 348 code-block metadata records (code contents are not duplicated)
- `data/generated/apis-tables.jsonl` — 506 normalized API reference table rows.
- `data/generated/api-records.jsonl` — 33 structured API records.
- `data/generated/api-section-index.jsonl` — 54 API document headings.
- `component-catalog.json` — existing 17-component catalog.

All derived records point back to a source path, source line where available, and Git blob SHA. The secret catalog records only documented secret names, purpose, support and rotation metadata; it does not contain credential values. The initial corpus batches use an FNV-1a 32-bit content fingerprint only as a quick hint; it is **not** a cryptographic integrity hash. The Git blob SHA identifies the source object. The specialized API datasets use the common record envelope defined in `schemas/harvest-record.schema.json`.

## Reproducible harvesting

Run with Python 3 (standard library only):

```bash
python3 scripts/harvest.py --root . --out data/generated
```

The script generates document, section, link, table, code-block metadata, API, version-mention, component and quality-report datasets. It does not overwrite or transform source Markdown. Review generated diffs and `quality_report.json` before committing a regenerated dataset.

## Processing boundary and quality rules

- Preserve original source files and paths.
- Keep documented facts separate from inferred/candidate data.
- Do not silently resolve broken links or infer undocumented API semantics.
- Do not copy code-block contents into generated metadata by default.
- Record incomplete or ambiguous provenance explicitly.
- Keep data in JSONL for streaming, validation and future indexing.

See [DATA-ENGINEERING.md](DATA-ENGINEERING.md) for the schema, baseline, quality checks and incremental roadmap.
