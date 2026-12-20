# Changelog

All notable user-facing changes to the software and documentation published from this repository. Versions follow the package version in `Directory.Build.props`; detailed download links and checksums are on the [GitHub Releases page](https://github.com/yaoyao1102/sheetflow-local/releases).

## [0.1.0] — 2026-12-19 — Early Access

Initial public release of two independent Windows desktop tools in one repository. Both are distributed as self-contained Windows x64 portable packages and use separate offline licenses that are not interchangeable.

### SheetFlow Local 0.1.0

- **Added:** Windows desktop GUI and CLI for local CSV/TSV/XLSX processing.
- **Added — Merge:** align multiple files by header name (not column position), warn about missing/extra/duplicate headers, detect common encodings with manual override, and write merged CSV/XLSX with row count, column mapping and failure report.
- **Added — Split:** group rows by a chosen column, preview groups/file names with dry-run, handle invalid or duplicate file names, and write child files plus a split manifest without overwriting existing files.
- **Added — Reconcile (Pro):** compare left/right tables on one or more key columns and report only-left, only-right, changed fields, duplicate keys and parse failures as difference details plus a summary.
- **Added — Rules (Pro):** save and reuse operation parameters between runs; GUI and CLI share the same offline ECDSA P-256 signed license.
- **Added — License tiers:** Lite is free (up to 3 files and 50,000 rows per run; merge/split only; no reconciliation). Pro removes the Lite limits and enables reconciliation and saved/reused rules. The license records an updates cutoff but does not disable the installed version after that date.
- **Added:** progress reporting, cancellation with temporary-file cleanup, start-menu install/uninstall scripts, and portable packaging.
- **Privacy:** core processing is local; no telemetry and no automatic upload of files, paths or crash reports.
- **Verified:** 35 automated tests; restore/build/test, fixture smoke checks and packaged CLI/GUI startup checks passed.
- **Known limits:** Windows x64 only; Excel input reads only the first worksheet of each workbook; macros are not executed; encrypted/password-protected workbooks are not supported; builds are not code-signed.

### SheetPrompt Local 0.1.0

- **Added:** Core, CLI and WPF GUI that batch-process CSV/XLSX rows through any OpenAI-compatible `/v1/chat/completions` endpoint chosen by the user.
- **Added:** per-row prompt templates with `{{column}}` placeholders, endpoint connection test and rendered-prompt preview.
- **Added:** five-row dry-run preview before a full run; progress, cancellation, automatic retries, separate failed-row marking in `ai_error`, and state-based resume.
- **Added:** read-only input files and output that preserves original columns and adds `ai_result` and `ai_error`; CSV/XLSX input and output, delimiter control, and all-text output option.
- **Added — License tiers:** Lite is free (up to 50 rows per run, concurrency fixed at 1, resume unavailable). Pro removes those limits, allows adjustable concurrency and resume, and uses an independent offline signed license.
- **Privacy:** the application itself has no telemetry; prompts and row data are sent only to the endpoint the user configures. No model weights or API credits are included. Model output can be wrong and should be reviewed before use.
- **Verified:** 27 automated tests covering templates, HTTP client, runner, retry/resume behavior, policy and independent license storage; local fake-endpoint end-to-end checks and packaged GUI startup smoke checks passed.
- **Known limits:** requires a reachable endpoint and model name; builds are not code-signed; intended for structured tabular prompts, not as a generic document or image extractor.

### Packaging, release and storefront

- **Artifacts:** `SheetFlow.Local-0.1.0-win-x64.zip` (Windows x64 self-contained portable package incl. GUI and CLI) and `SheetPrompt.Local-0.1.0-win-x64.zip` in Release v0.1.0, with `SHA256SUMS.txt`.
- **Distribution:** GitHub Releases provides the free Lite downloads; itch.io listings offer Pro early-bird licenses:
  - SheetFlow Local — early bird $29, regular $39 after the early-bird period (see the listing for current price).
  - SheetPrompt Local — early bird $19, regular $29 after the early-bird period (see the listing for current price).
- **License delivery:** Pro licenses are currently issued manually per order. After purchase, contact the seller through the itch.io support/message channel with the order number; see [购买与许可证交付](docs/购买与许可证交付.md) for activation steps. Never share private keys or a delivered license file publicly.
- **Documentation & repository:** README aligned with delivered behavior and routed bug/purchase/security questions to the right channels; original cover and illustrative workflow artwork added under `assets/itch/` with reproducible generator scripts; added the buyer license-delivery and activation guide, v0.1.0 release verification record, security policy (private reporting through itch.io support), and structured GitHub Bug report / Feature suggestion forms with synthetic-data safeguards. EULA and privacy policy remain drafts pending final legal details.

[0.1.0]: https://github.com/yaoyao1102/sheetflow-local/releases/tag/v0.1.0
