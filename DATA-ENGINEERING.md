# Data engineering and harvesting

## Baseline snapshot

- Repository: `kirchedesballerbasti-beep/projectv2`
- Captured commit: `d05bbc1040785bc88ed9f960f1b84e6c7cfa3554`
- Inventory: 51 Markdown files; 1,019,756 bytes across the Markdown/JSON tree.
- The corpus includes technical documentation, API reference material, migration guides, security configuration and operational guidance.
- `apis.md` alone contains 54 headings, 48 Markdown tables and approximately 506 non-header table rows. These tables are a high-value structured source.

## Repository integrity finding

The existing README and `SORTING-STATUS.md` describe a different repository/layout (a 41-file source mirror under `source/docs/`), while the current `main` tree contains a flat set of Markdown files and no `source/docs/` tree. Treat the current repository snapshot as the authoritative working corpus. Do not claim upstream mirroring or source/destination SHA verification until the upstream repository and original relative paths can be confirmed.

## Data products

Run `python3 scripts/harvest.py --root . --out data/generated` after cloning the repository.

| Output | Contents |
|---|---|
| `documents.jsonl` | File identity, title, size, SHA-256, word count, headings, duplicate groups |
| `sections.jsonl` | Heading hierarchy, anchors, line numbers and stable section IDs |
| `links.jsonl` | Markdown link/image edges, target type and source line |
| `tables.jsonl` | Normalized Markdown table rows with source, table number, headers and line |
| `code_blocks.jsonl` | Code block metadata and SHA-256 fingerprint; code is not copied by default |
| `api_records.jsonl` | Field/value API records extracted from tables in `apis.md` |
| `components.jsonl` | Existing component catalog records, preserving evidence references |\n| `secrets-catalog.jsonl` | 137 documented secret metadata records; no secret values |\n| `automated-migration-actions.jsonl` | 13 documented automated migration actions |\n| `manual-migration-heading-index.jsonl` | 84 manual migration headings and release context |\n| `release-feature-index.jsonl` | 82 release and configuration feature entries |
| `version_mentions.jsonl` | Release/version mentions with file and line provenance |
| `quality_report.json` | Duplicate candidates, missing titles, unresolved local links and extraction totals |

JSONL is used so each record can be streamed, indexed and independently validated. Every record carries source path and line/section provenance where applicable. The reproducible generator uses SHA-256 to detect exact duplicates; filename similarity is only a candidate, never proof. Initial checked-in batch snapshots use FNV-1a 32-bit fingerprints for quick comparison only, not integrity or duplicate proof.

## Quality and safety rules

1. Preserve original Markdown; generated data never overwrites source files.
2. Keep extracted facts separate from inferred/candidate records.
3. Every extracted record must include source path and stable location.
4. Normalize whitespace and Markdown formatting only in derived fields; never rewrite source.
5. Do not silently resolve broken links or infer undocumented API semantics.
6. Code blocks are fingerprinted, not copied, by default. This avoids duplicating configuration examples and possible credential-like strings into derived outputs.
7. Mark incomplete or ambiguous provenance explicitly.
8. The generator uses Python standard library only and is deterministic for the same corpus.
9. Review output diffs and quality report before committing generated snapshots.

## Initial snapshot validation\n\nSee `data/generated/quality-report-snapshot.json` for counts and explicit limitations. All nine corpus JSONL batches were parsed and checked for unique record IDs (4,014/4,014). The focused extracts add 137 secret metadata records, 13 automated migration action entries, 84 manual migration headings and 82 release-feature entries. The 506 API table rows and the 33 API records are additional focused extracts from `apis.md`; they intentionally overlap the general corpus table-row harvest.\n\n## Next stages (incremental)

- Recover/confirm the source repository and original paths; reconcile the README/status mismatch.
- Add a versioned API taxonomy and map each API table to its parent application.
- Extract migration actions into typed records (from-version, to-version, action, manual/automated, reversibility, backup requirement).
- Parse configuration examples into key paths and value types with secret redaction.
- Build a component dependency graph from documented evidence and validate catalog edges.
- Add source freshness checks and a periodic harvesting workflow.
- Add semantic embeddings/search only after deterministic records and provenance are stable.
