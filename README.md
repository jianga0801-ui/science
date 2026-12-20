<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
  <img alt="Science Skills — Open-Source Scientific Agent Skills Suite" src="docs/assets/banner-light.svg" width="100%">
</picture>

<br/>

[![License](https://img.shields.io/badge/License-Apache_2.0-0ea5e9?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.1.0-10b981?style=for-the-badge)](CHANGELOG.md)
[![Skills](https://img.shields.io/badge/Skills-41-6366f1?style=for-the-badge)](docs/inventory/skills-inventory.md)
[![Python](https://img.shields.io/badge/Python-3.10+-3b82f6?style=for-the-badge&logo=python&logoColor=white)](skills/science_skills_common/pyproject.toml)
[![CI](https://img.shields.io/github/actions/workflow/status/jianga0801-ui/science/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/jianga0801-ui/science/actions/workflows/ci.yml)

<br/>

**English** · [简体中文](README.zh-CN.md)

[Quick Start](#-quick-start) · [All 41 Skills](#-skills-catalog-41) · [Architecture](#-how-it-works) · [Network Profiles](#-network-profiles) · [Science Doctor](#-science-doctor) · [Contributing](#-contributing)

</div>

---

**Science Skills** is a fully open-source suite of **41 agent skills** that equips AI coding and research assistants (**Claude Code, Codex, Cursor, Dify, LangGraph**, etc.) to work reliably with major scientific databases and models — spanning life sciences, chemistry, clinical research, academic literature, and digital humanities.

> [!NOTE]
> Science Skills does **not** replace upstream databases. It provides structured agent instructions (`SKILL.md`), rate-limited Python scripts, China-aware network profiles, Chinese query normalizers, BibTeX citations, and local diagnostics so agents make safer, more reproducible, attribution-preserving calls.

---

## ✨ Highlights

<table>
  <tr>
    <td width="50%">
      <h4>🔬 41 Multi-Disciplinary Skills</h4>
      Covers literature, proteins &amp; 3D structures, genomics &amp; variants, pathways &amp; ontologies, chemistry &amp; clinical trials, plus ancient inscription restoration (Aeneas / Ithaca). Includes 34 ready-to-cite <code>citation.bib</code> files.
    </td>
    <td width="50%">
      <h4>🌏 China-First Network Layer</h4>
      Separates official API endpoints from download mirrors via <code>base</code>, <code>china</code> (default), and <code>enterprise</code> profiles — with PDBJ mirrors, Europe PMC fallback, transparent gzip decoding, and non-retryable 429 fast-fail.
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h4>🇨🇳 Chinese Query Normalization</h4>
      Built-in rule-based Chinese-to-English query normalizers across 12 major databases (PubMed, PDB, UniProt, AlphaFold, PubChem, ChEMBL, OpenAlex, openFDA, Ensembl, ClinVar, dbSNP, gnomAD).
    </td>
    <td width="50%">
      <h4>🛡️ Safe &amp; Cross-Platform by Default</h4>
      First-class Windows PowerShell + macOS/Linux support, cross-process file locks, proxy credential redaction, a dual-platform <code>credentials</code> protocol, centralized <code>.licenses/</code> tracking, and zero-leak <code>science_doctor.py</code>.
    </td>
  </tr>
</table>

---

## 🧭 How It Works

```mermaid
flowchart LR
    U["Researcher / AI Agent<br/>(Claude Code · Codex · Cursor · Dify · LangGraph)"] --> S["SKILL.md + Normalizers<br/>Chinese → Standard English / IDs"]
    S --> C["science_skills_common<br/>HttpClient · Rate Limiter · Gzip · Redaction"]
    P["Network Profile<br/>china (default) · base · enterprise"] -.-> C
    C --> API["Official Scientific APIs<br/>PubMed · UniProt · OpenAlex · Ensembl · ChEMBL · Open Targets ..."]
    C --> MIR["Configured Mirrors &amp; Fallbacks<br/>PDBJ · Europe PMC · Local GTF Cache"]
```

---

## 🚀 Quick Start

### 1. Clone & Install

```powershell
# Clone repository
git clone https://github.com/jianga0801-ui/science.git
cd science

# Install shared HTTP & network-profile package
python -m pip install .\skills\science_skills_common
```

<details>
<summary><b>macOS / Linux / Git Bash commands &amp; Agent skill paths</b></summary>

```bash
git clone https://github.com/jianga0801-ui/science.git
cd science
python -m pip install ./skills/science_skills_common
```

Copy `skills/` into your AI agent's skill/plugin directory, then restart your terminal:
- **Claude Code**: `~/.claude/plugins/` (Windows: `%USERPROFILE%\.claude\plugins\`)
- **Codex / Cursor / `.agents`**: `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills\`)

Full guide: [docs/install-guide.md](docs/install-guide.md)

</details>

### 2. Verify Your Environment

```powershell
# Offline local check (no external network requests)
python tools/science_doctor.py --no-network

# Full check including PubMed & PDBJ connectivity probes
python tools/science_doctor.py
```

### 3. Try Offline Query Normalization

Preview how a Chinese biomedical question turns into a standard English query — zero network calls required:

```powershell
python skills/pubmed_database/scripts/pubmed_api.py normalize --query "肺癌免疫治疗综述"
python skills/pdb_database/scripts/pdb_query_normalizer.py --query "人源蛋白酶晶体结构"
```

> [!TIP]
> The default network profile is **`china`**, so users in mainland China get PDBJ download acceleration, Europe PMC fallback, and domestic PyPI mirror config out of the box with zero extra setup.

---

## 📚 Skills Catalog (41)

Full network & script audit: [docs/inventory/skills-inventory.md](docs/inventory/skills-inventory.md)

<details open>
<summary><b>🧬 Genomics, Variants &amp; Regulation (13)</b></summary>

| Skill | Focus | Highlights |
|---|---|---|
| [`alphagenome_single_variant_analysis`](skills/alphagenome_single_variant_analysis/SKILL.md) | Single-variant regulatory impact &amp; tracks | Local `--gtf_path` / `ALPHAGENOME_GTF_PATH`, fuzzy tissue search |
| [`alphagenome_variant_impact_score`](skills/alphagenome_variant_impact_score/SKILL.md) | AlphaGenome AVI scoring &amp; VCF annotation | Saturation mutagenesis scans, GENCODE v46 GTF queries |
| [`alphagenome_atlas_website_links`](skills/alphagenome_atlas_website_links/SKILL.md) | AlphaGenome Atlas deep-links | Multi-modality filtering &amp; Ref vs. Alt track charts |
| [`ensembl_database`](skills/ensembl_database/SKILL.md) | Genes, transcripts, VEP &amp; ID mapping | Chinese normalizer |
| [`clinvar_database`](skills/clinvar_database/SKILL.md) | Clinical variant pathogenicity | Chinese normalizer |
| [`dbsnp_database`](skills/dbsnp_database/SKILL.md) | rsID &amp; short-variant annotations | Chinese normalizer |
| [`gnomad_database`](skills/gnomad_database/SKILL.md) | Population allele frequencies &amp; constraint | Chinese normalizer |
| [`gtex_database`](skills/gtex_database/SKILL.md) | Tissue expression &amp; eQTLs | GTEx v2 API |
| [`encode_ccres_database`](skills/encode_ccres_database/SKILL.md) | ENCODE / SCREEN cis-regulatory elements | GraphQL + Portal API |
| [`jaspar_database`](skills/jaspar_database/SKILL.md) | Transcription factor binding motifs | JASPAR REST v1 |
| [`unibind_database`](skills/unibind_database/SKILL.md) | Direct TF–DNA binding sites | UniBind API |
| [`ucsc_conservation_and_tfbs`](skills/ucsc_conservation_and_tfbs/SKILL.md) | Evolutionary conservation &amp; TFBS tracks | UCSC Genome Browser API |
| [`ncbi_sequence_fetch`](skills/ncbi_sequence_fetch/SKILL.md) | Nucleotide/protein sequences &amp; CDS ORF | Transparent gzip handling |

</details>

<details>
<summary><b>🧪 Proteins &amp; Structural Biology (10)</b></summary>

| Skill | Focus | Highlights |
|---|---|---|
| [`uniprot_database`](skills/uniprot_database/SKILL.md) | Protein annotations, ID mapping &amp; SPARQL | Chinese normalizer |
| [`pdb_database`](skills/pdb_database/SKILL.md) | 3D structures, metadata &amp; mmCIF/PDB downloads | Chinese normalizer + PDBJ mirror fallback |
| [`alphafold_database_fetch_and_analyze`](skills/alphafold_database_fetch_and_analyze/SKILL.md) | AlphaFold DB structures, pLDDT &amp; PAE | Chinese normalizer |
| [`foldseek_structural_search`](skills/foldseek_structural_search/SKILL.md) | Fast 3D structural similarity search | Foldseek web API |
| [`interpro_database`](skills/interpro_database/SKILL.md) | Protein families, domains &amp; functional sites | EMBL-EBI InterPro API |
| [`human_protein_atlas_database`](skills/human_protein_atlas_database/SKILL.md) | Tissue/subcellular protein expression | Unified latest `proteinatlas.org` |
| [`string_database`](skills/string_database/SKILL.md) | Protein–protein interaction networks | Enrichment &amp; network queries |
| [`protein_sequence_msa`](skills/protein_sequence_msa/SKILL.md) | Multiple sequence alignment | EMBL-EBI Clustal Omega |
| [`protein_sequence_similarity_search`](skills/protein_sequence_similarity_search/SKILL.md) | Homology search | UniProt BLAST &amp; MMseqs2 |
| [`pymol`](skills/pymol/SKILL.md) | Local PyMOL structural visualization | Includes CA-trace cartoon recipes |

</details>

<details>
<summary><b>📖 Academic Literature (5)</b></summary>

| Skill | Focus | Highlights |
|---|---|---|
| [`pubmed_database`](skills/pubmed_database/SKILL.md) | Biomedical literature, abstracts &amp; linking | Chinese normalizer + Europe PMC auto-fallback |
| [`literature_search_openalex`](skills/literature_search_openalex/SKILL.md) | Open scholarly graph, citations &amp; OA PDFs | Chinese normalizer, keyless support, 429 plan-gate handling |
| [`literature_search_europepmc`](skills/literature_search_europepmc/SKILL.md) | Europe PMC search &amp; open full text | REST webservices |
| [`literature_search_arxiv`](skills/literature_search_arxiv/SKILL.md) | arXiv preprints, PDF &amp; TeX source | Query syntax reference |
| [`literature_search_biorxiv`](skills/literature_search_biorxiv/SKILL.md) | bioRxiv / medRxiv preprints | Date-range &amp; DOI search |

</details>

<details>
<summary><b>💊 Chemistry, Drugs &amp; Clinical Research (5)</b></summary>

| Skill | Focus | Highlights |
|---|---|---|
| [`pubchem_database`](skills/pubchem_database/SKILL.md) | Compounds, properties, safety &amp; similarity | Chinese normalizer + POST InChI resolution |
| [`chembl_database`](skills/chembl_database/SKILL.md) | Bioactivity, molecules &amp; targets | Chinese normalizer |
| [`opentargets_database`](skills/opentargets_database/SKILL.md) | Target–disease evidence &amp; drug candidates | MONDO/EFO IDs &amp; `get-disease-drugs --min-stage` |
| [`openfda_database`](skills/openfda_database/SKILL.md) | FDA drugs, adverse events, labels &amp; NDCs | Chinese normalizer + active/discontinued NDC recipes |
| [`clinical_trials_database`](skills/clinical_trials_database/SKILL.md) | ClinicalTrials.gov v2 registry &amp; eligibility | Structured study schema |

</details>

<details>
<summary><b>🕸️ Pathways &amp; Ontologies (3) · 🏛️ Digital Humanities (1) · ⚙️ Core &amp; Tooling (4)</b></summary>

| Category | Skill | Description |
|---|---|---|
| Pathways &amp; Ontologies | [`reactome_database`](skills/reactome_database/SKILL.md) | Pathway enrichment, hierarchy &amp; diagram export (`svg`/`jpg`/`png`) |
| Pathways &amp; Ontologies | [`quickgo_database`](skills/quickgo_database/SKILL.md) | Gene Ontology (GO) &amp; ECO evidence annotations |
| Pathways &amp; Ontologies | [`embl_ebi_ols`](skills/embl_ebi_ols/SKILL.md) | Biomedical ontology term resolution (OLS4) |
| Digital Humanities | [`predictingthepast`](skills/predictingthepast/SKILL.md) | Ancient Latin (**Aeneas**) &amp; Ancient Greek (**Ithaca**) inscription restoration, dating, attribution &amp; parallels |
| Core &amp; Tooling | [`science_skills_common`](skills/science_skills_common/SKILL.md) | Shared `HttpClient`, network profiles, rate limiter &amp; Chinese query policy |
| Core &amp; Tooling | [`credentials`](skills/credentials/SKILL.md) | Safe API key verification &amp; hidden-input setup (**Windows PowerShell + bash**) |
| Core &amp; Tooling | [`uv`](skills/uv/SKILL.md) | Fast isolated Python script runner setup |
| Core &amp; Tooling | [`workflow_skill_creator`](skills/workflow_skill_creator/SKILL.md) | Scaffold new reusable workflow skills with placement guidelines |

</details>

---

## 🌐 Network Profiles & Optional Proxy

Profiles use a **`base + overlay`** architecture (`config/network_profiles/`, generated via `python tools/merge_profiles.py`):

| Profile | Behavior | When to Use |
|---|---|---|
| `china` *(default)* | Official APIs + PDBJ download mirror + Europe PMC fallback + Tsinghua/Aliyun PyPI mirrors | Mainland China (zero config) |
| `base` | Official sources only, no mirror rewriting | Global / unrestricted networks |
| `enterprise` | Intranet / private-mirror template via `SCIENCE_NETWORK_PROFILE_DIR` | Institutional / air-gapped networks |

```powershell
# Switch network profile (PowerShell)
$env:SCIENCE_NETWORK_PROFILE = "base"

# Optional proxy (checked in order: SCIENCE_PROXY > HTTPS_PROXY > HTTP_PROXY)
$env:SCIENCE_PROXY = "http://127.0.0.1:7890"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_NETWORK_PROFILE="base"
export SCIENCE_PROXY="http://127.0.0.1:7890"
```

> [!IMPORTANT]
> Never paste proxy credentials or API keys into chats or logs. Use the [`credentials`](skills/credentials/SKILL.md) skill protocol for safe `.env` setup. `science_doctor.py` checks presence only and never prints secret values.

---

## 🩺 Science Doctor & Repository Checks

```powershell
python tools/science_doctor.py --no-network   # Fast offline JSON diagnostics
python tools/science_doctor.py --auto-heal    # Auto-install missing uv & mirror config
python tools/release_check.py                 # Validate all 41 skills, profiles, adapters & docs
python -m unittest discover -s tests -v       # Run full test suite (119 tests)
```

---

## 🤖 Agent Compatibility

Thin, logic-free adapter declarations live under `adapters/`:

| Agent / Framework | Adapter Path | Notes |
|---|---|---|
| **Claude Code** | [`adapters/claude-code/`](adapters/claude-code/README.md) | Native plugin / `skills/` discovery |
| **Codex** | [`adapters/codex/`](adapters/codex/README.md) | Loads repository `skills/` structure directly |
| **Cursor** | [`adapters/cursor/`](adapters/cursor/README.md) | Project rules pointing to `skills/` |
| **Dify** | [`adapters/dify/`](adapters/dify/README.md) | External tool mapping without code duplication |
| **LangGraph** | [`adapters/langgraph/`](adapters/langgraph/README.md) | Compose skill scripts as graph nodes |

---

## ⚖️ Compliance, Attribution & License

- **Database Terms &amp; `.licenses/`**: Users must follow each data source's terms, rate limits, and citation rules (see [docs/inventory/data-source-license-matrix.md](docs/inventory/data-source-license-matrix.md)). First-use skill acknowledgments are centralized in `.licenses/<skill_name>_LICENSE.txt` (git-ignored).
- **Upstream Attribution**: Derived from [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills) (code: Apache-2.0; prompt text: CC-BY-4.0). See [NOTICE](NOTICE) for full attribution. **This is not an official Google product.**
- **License**: [Apache License 2.0](LICENSE) · Copyright 2026 Jinxiao Wang.

---

## 🤝 Contributing

Issues and PRs are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [docs/troubleshooting.md](docs/troubleshooting.md), and [CHANGELOG.md](CHANGELOG.md).

<div align="center">
  <sub>If Science Skills saves you time in research, consider giving it a ⭐ on GitHub!</sub>
</div>
