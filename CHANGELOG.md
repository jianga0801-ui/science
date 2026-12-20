# Changelog

All notable changes to Science Skills are documented here.

## 1.1.0 - 2026-12-20

Selectively integrated upstream `google-deepmind/science-skills` (`v1.0.4`–`v1.4.0`) fixes and new skills while preserving `science_skills_common` (China-first network profiles, mirrors, fallbacks, Windows locks, and Chinese query normalizers). Positioned as a general scientific research skills suite (**41 skills**).

### Added

- **4 new skills**:
  - `credentials`: Cross-platform Safe Credentials Protocol enhanced with both Windows PowerShell (`Select-String -Quiet`, `Read-Host -AsSecureString`) and macOS/Linux bash templates.
  - `alphagenome_variant_impact_score`: AlphaGenome Variant Impact (AVI) scoring, VCF/TSV/Parquet annotation, saturation mutagenesis region scans, and GENCODE v46 GTF queries.
  - `alphagenome_atlas_website_links`: Deep-link and Ref vs. Alt track prediction URL generator for the AlphaGenome Atlas.
  - `predictingthepast`: Ancient Latin (Aeneas) and Ancient Greek (Ithaca) inscription restoration, attribution, dating, contextualization, and embedding.
- **34 `references/citation.bib` files** across database and tool skills for direct BibTeX citation support.
- **AlphaGenome local GTF & fuzzy matching**: Added `--gtf_path` / `ALPHAGENOME_GTF_PATH` support in `lookup_gene_info.py`, `visualize_genome_tracks.py`, and `visualize_variant_effects.py`; added `difflib` fuzzy & prefix matching and `--mapping_path` in `resolve_ontology_terms.py`.
- **Open Targets `get-disease-drugs`**: Added `get-disease-drugs <disease_id> [--min-stage <stage>]` subcommand using the updated `maximumClinicalStage` enum and MONDO/EFO disease IDs.
- **Documentation recipes**: Added PyMOL CA-only `cartoon_trace` recipe, openFDA active/discontinued NDC lookup recipe, and `workflow_skill_creator` Rule 7 skill placement guide.

### Changed

- **`http_client.py` enhancements**: Added transparent gzip decompression for `.text`, `.json()`, and `HttpError.json()` (leaving raw `.gz` binary downloads via `fetch_bytes()` untouched), and immediate non-retryable abort for plan-gated HTTP 429 errors (`Plan upgrade required`).
- **Centralized `.licenses/` notifications**: Migrated all 34 existing skills from per-skill `LICENSE_NOTIFICATION.txt` to workspace-root `.licenses/<skill_name>_LICENSE.txt` and added `.licenses/` to `.gitignore`.

### Fixed

- **Human Protein Atlas (`hpa_cli.py`)**: Unified API and XML requests under `https://www.proteinatlas.org/` instead of hardcoded `v25.proteinatlas.org`.
- **Reactome (`reactome_analysis.py`)**: Fixed binary image `Accept` headers (`svg` → `image/svg+xml`, `jpg` → `image/jpeg`).
- **NCBI Sequence Fetch (`ncbi_fetch.py`)**: Transparently decompresses gzip-encoded E-utilities payloads.
- **OpenAlex (`openalex_cli.py`)**: Supported keyless usage out of the box, stopped retrying plan-gated HTTP 429 errors, and expanded `rate-limit` header output.
- **PubChem (`pubchem_api.py`)**: Switched InChI resolution to HTTP `POST` and auto-prepended `pug/` to bare `query` paths.
- **bioRxiv (`search_by_dates.py`)**: Fixed pagination termination threshold (`BIORXIV_PAGE_SIZE = 30`).
- **AlphaGenome (`visualize_variant_effects.py`)**: Guarded `colored_sashimi_plot` against zero-total junction counts.

## 1.0.0 - 2026-12-20

Unified full open-source release under the Apache License 2.0. All previously separate skills, adapters, and network profiles are now freely available in this repository.

### Added

- **Full 37-skill suite**: Added 34 additional scientific database and workflow skills alongside `pubmed_database`, `pdb_database`, and `science_skills_common` — including AlphaFold, AlphaGenome, ChEMBL, ClinicalTrials, ClinVar, dbSNP, EMBL-EBI OLS, ENCODE cCREs, Ensembl, Foldseek, gnomAD, GTEx, Human Protein Atlas, InterPro, JASPAR, arXiv, bioRxiv, Europe PMC, OpenAlex, NCBI Sequence, openFDA, Open Targets, Protein MSA, Protein Sequence Similarity, PubChem, PyMOL, QuickGO, Reactome, STRING, UCSC Conservation & TFBS, UniBind, UniProt, `uv`, and `workflow_skill_creator`.
- **Chinese query normalizers** extended across AlphaFold, ChEMBL, ClinVar, dbSNP, Ensembl, gnomAD, OpenAlex, openFDA, PDB, PubChem, PubMed, and UniProt.
- **Additional Agent adapters**: Added `dify` and `langgraph` alongside `codex`, `claude-code`, and `cursor`.
- **Network profile overlay system**: Added `config/network_profiles/china.overlay.json`, `enterprise.overlay.json`, and `tools/merge_profiles.py` to generate runtime profiles (`base`, `china`, `enterprise`).
- **Expanded test coverage**: Added full test suites covering Chinese query normalizers, network profile parity, fast-fail fallback behavior, script entrypoints, and repository checks.

### Changed

- Removed edition tiers (Free / Pro / Enterprise commercial splits) and commercial EULA / customer package ID requirements; everything is now unified under Apache-2.0 (preserving upstream Google DeepMind Apache-2.0 and CC-BY-4.0 attribution in `NOTICE`).
- Retained all `0.1.1` concurrency, fallback resilience, query normalization, and credential redaction fixes.

## 0.1.1 - 2026-05-28

Patch release addressing thread concurrency, fallback resilience, query normalization, and credential security.

### Added

- Core HTTP client tests in `tests/test_http_client.py` covering redaction, fallback exception chaining, and batch fetching.
- License headers on normalizer scripts.

### Fixed

- **Concurrency & Thread Safety**: Initialized `_proxy_opener` eagerly in `__init__` rather than lazily to avoid race conditions under multi-threading.
- **Lock Warning Safety**: Synced read/write of proxy-limiter fallback warning using a module-level thread lock to prevent duplicate console warnings.
- **Fallback Exception Chaining**: Enhanced `fetch_with_fallback` to chain prior failures using `__cause__` and attach details under `__notes__` on Python 3.11+.
- **Query Normalization Priority**: Sorted PubMed translation rules descending by prefix length to avoid premature short-word matching (matching PDB normalizer behavior).
- **China Mirror Resilience**: Configured PDB coordinate downloader to gracefully fall back to official RCSB servers if the Chinese mirror (PDBJ) is unreachable.
- **Credential Protection**: Added proxy credential scrubbing (`_redact_proxy_url`).

## 0.1.0 - 2026-05-28

Initial open-source release with `pubmed_database`, `pdb_database`, `science_skills_common`, China-first network profile defaults, `science_doctor.py`, and `release_check.py`.
