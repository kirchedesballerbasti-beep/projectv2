# x-docs-intelligence

This repository is a **sorting and filing layer** for Markdown files from [agentballerbasti-delulu/x-docs-to-data](https://github.com/agentballerbasti-delulu/x-docs-to-data).

## Structure

- `source/docs/` — verbatim copies of source Markdown files, preserving original relative paths.
- `catalog/` — category indexes that sort documents by subject and link to the preserved source copies.
- `SORTING-STATUS.md` — current inventory, progress counter, category totals, and source manifest.

## Processing boundary

This repository does **not** extract, summarize, interpret, enrich, or transform source data. Downstream scripts are responsible for processing. The Markdown files are copied as-is; catalog files are navigation and classification metadata only.

Existing destination files are not overwritten. New source files are added under their original relative paths. Review `SORTING-STATUS.md` for coverage and the 200-file milestone.

## Current coverage

**41 unique source Markdown files** have been mirrored and categorized from the current source repository snapshot. The milestone is 200 unique source Markdown files.
