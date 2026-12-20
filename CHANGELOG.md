# Changelog

All notable changes to Science Skills are documented here.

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
