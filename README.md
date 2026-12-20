# Science Skills

> Open-source agent skills suite for general scientific research workflows (life sciences, chemistry, clinical research, academic literature, and digital humanities), with China-network awareness, Chinese query normalization helpers, and local diagnostics.

**Language**: English (this page) | [简体中文](README.zh-CN.md)

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-green.svg)](CHANGELOG.md)
[![Skills](https://img.shields.io/badge/skills-41-blue.svg)](docs/inventory/skills-inventory.md)

Science Skills is an open-source general scientific research bundle of **41** agent "skills" that AI coding or research agents (Claude Code, Codex, Cursor, Dify, LangGraph, etc.) can load to query scientific databases and models — literature, proteins, structures, genomics, variants, pathways, chemistry, clinical trials, and ancient inscription restoration (`predictingthepast`) — in a reliable, China-network-friendly way.

It does **not** replace the upstream databases. It provides local agent instructions, scripts, network profiles, Chinese query normalizers, diagnostics, and metadata so agents make safer, more consistent, attribution-preserving calls.

---

## Table of Contents

1. [What's included](#whats-included)
2. [Installation](#installation)
3. [Quick start](#quick-start)
4. [Network profiles](#network-profiles)
5. [Optional proxy](#optional-proxy)
6. [Science Doctor](#science-doctor)
7. [Agent compatibility](#agent-compatibility)
8. [Database terms of use](#database-terms-of-use)
9. [Attribution](#attribution)
10. [Contributing](#contributing)
11. [License](#license)
12. [Disclaimer](#disclaimer)

---

## What's included

| Component | Items |
|---|---|
| Skills (41) | General scientific research suite across literature (`pubmed`, `openalex`, `europepmc`, `arxiv`, `biorxiv`), proteins & structures (`uniprot`, `pdb`, `alphafold`, `foldseek`, `interpro`, `hpa`, `string`, `pymol`, `protein_sequence_msa`, `protein_sequence_similarity_search`), genomics & regulation (`ensembl`, `clinvar`, `dbsnp`, `gnomad`, `gtex`, `alphagenome_single_variant_analysis`, `alphagenome_variant_impact_score`, `alphagenome_atlas_website_links`, `encode_ccres`, `jaspar`, `unibind`, `ucsc_conservation_and_tfbs`, `ncbi_sequence_fetch`), pathways & ontologies (`reactome`, `quickgo`, `embl_ebi_ols`), chemistry & clinical (`pubchem`, `chembl`, `openfda`, `opentargets`, `clinical_trials`), digital humanities / epigraphy (`predictingthepast` — Aeneas Latin & Ithaca Ancient Greek), and core tooling (`science_skills_common`, `credentials`, `uv`, `workflow_skill_creator`). Includes `references/citation.bib` for 34 skills. See [docs/inventory/skills-inventory.md](docs/inventory/skills-inventory.md). |
| Network profiles | `china` (**built-in default**, China-optimized mirrors for selected downloads + Europe PMC fallback), `base` (official sources only), `enterprise` (intranet / private mirror template) |
| Adapters (5) | Codex, Claude Code, Cursor, Dify, LangGraph |
| Tools | `science_doctor.py` (local diagnostic), `release_check.py` (repo sanity check), `merge_profiles.py` (base + overlay profile generator) |
| Chinese query normalizers | AlphaFold, ChEMBL, ClinVar, dbSNP, Ensembl, gnomAD, OpenAlex, openFDA, PDB, PubChem, PubMed, UniProt |

---

## Installation

1. Copy the skills into your AI agent's skills / plugin location:
   - **Claude Code (CLI plugin)**: place under `~/.claude/plugins/` (Windows: `%USERPROFILE%\.claude\plugins\`).
   - **Codex / Cursor / `.agents`**: copy `skills/` into `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills\`) or your client's configured skills path.
2. Install the shared Python package from the repository root:

```powershell
python -m pip install .\skills\science_skills_common
```

```bash
python -m pip install ./skills/science_skills_common
```

3. Restart your AI terminal so it picks up the skills.

The default network profile is `china`, so users on the Chinese mainland get sensible defaults out of the box without extra setup.

If anything looks off, run the local diagnostic:

```powershell
python tools/science_doctor.py
```

For step-by-step setup and troubleshooting, see [docs/install-guide.md](docs/install-guide.md) and [docs/troubleshooting.md](docs/troubleshooting.md).

---

## Quick start

Preview how a Chinese question becomes a PubMed query — without sending any network request:

```powershell
python skills/pubmed_database/scripts/pubmed_api.py normalize --query "肺癌免疫治疗综述"
```

Preview a PDB structure lookup:

```powershell
python skills/pdb_database/scripts/pdb_query_normalizer.py --query "人源蛋白酶晶体结构"
```

When a workflow calls a third-party database, keep returned identifiers (PMID, DOI, PDB ID, UniProt Accession, CID, NCT ID, etc.) intact in downstream notes — they are how upstream citations and attribution are preserved.

---

## Network profiles

Science Skills separates API access from file-download mirrors using a `base + overlay` architecture (`config/network_profiles/`).

| Profile | What it does |
|---|---|
| `china` (**built-in default**) | China-optimized: official sources for API queries, configured mirrors for selected large downloads (e.g. PDB coordinate files via PDBJ), Europe PMC fallback for PubMed, and Tsinghua/Aliyun PyPI mirrors for `uv`. |
| `base` | Official sources only — no mirror overrides. Suitable for global environments. Opt in via `SCIENCE_NETWORK_PROFILE=base`. |
| `enterprise` | Intranet / self-hosted template. Supply your own private endpoint config via `SCIENCE_NETWORK_PROFILE_DIR`. |

To switch profiles, set `SCIENCE_NETWORK_PROFILE`:

```powershell
# PowerShell
$env:SCIENCE_NETWORK_PROFILE = "base"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_NETWORK_PROFILE="base"
```

See [config/network_profiles/README.md](config/network_profiles/README.md) and [docs/inventory/network-risk-matrix.md](docs/inventory/network-risk-matrix.md) for details.

---

## Optional proxy

Proxy configuration is optional. The shared HTTP client checks `SCIENCE_PROXY` first, then `HTTPS_PROXY`, then `HTTP_PROXY`.

```powershell
# PowerShell
$env:SCIENCE_PROXY = "http://127.0.0.1:7890"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_PROXY="http://127.0.0.1:7890"
```

Do not paste private proxy credentials into chats, documents, or logs. Science Doctor only reports whether a proxy variable is set — it never prints the value.

---

## Science Doctor

A local diagnostic that reports Python / `uv` versions, active network profile, package manifest status, `.env` presence, proxy configuration status, temp-lock-file accessibility, and (optionally) PubMed / PDBJ connectivity probes.

```powershell
# Local only (no network)
python tools/science_doctor.py --no-network

# Full diagnostic with network probes
python tools/science_doctor.py
```

It does not read `.env` contents and does not print secrets.

---

## Agent compatibility

Adapter declarations and integration notes are included for:

- **Codex** — `adapters/codex/`
- **Claude Code** — `adapters/claude-code/`
- **Cursor** — `adapters/cursor/`
- **Dify** — `adapters/dify/`
- **LangGraph** — `adapters/langgraph/`

The skills themselves are agent-neutral Markdown + Python.

---

## Database terms of use

Science Skills is an automation aid; it does not own or sublicense any third-party database content. You are responsible for following each data source's terms, rate limits, account policies, citation requirements, and usage restrictions. First-use skill license acknowledgments are stored centrally under `.licenses/<skill_name>_LICENSE.txt` in your workspace root (ignored by `.gitignore`).

Full per-source matrix: [docs/inventory/data-source-license-matrix.md](docs/inventory/data-source-license-matrix.md).

Do **not** use this package to bypass third-party rate limits or licensing terms.

---

## Attribution

This project is derived from [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills).

- **Code** components derived from the upstream project are governed by the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
- **Prompt / instruction text** components derived from the upstream project are governed by [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).

See `NOTICE` for the complete attribution statement and modifications relative to the upstream project.

**This is not an official Google product.** Google LLC is not responsible for this distribution, its quality, its support, or its downstream use.

---

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, test commands, and review expectations. Security reports: see [SECURITY.md](SECURITY.md).

If you find this project useful, a GitHub star helps others discover it.

---

## License

[Apache License 2.0](LICENSE). Copyright 2026 Jinxiao Wang.

---

## Disclaimer

Science Skills is provided "AS IS", without warranty of any kind. The authors are not responsible for any direct or indirect damages arising from the use of this software, including but not limited to loss of research data, third-party database account suspension, or business interruption. You assume all risks associated with use.
