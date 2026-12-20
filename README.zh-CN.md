<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
  <img alt="Science Skills — 面向通用科研工作流的开源 Agent 技能库" src="docs/assets/banner-light.svg" width="100%">
</picture>

<br/>

[![License](https://img.shields.io/badge/License-Apache_2.0-0ea5e9?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.1.0-10b981?style=for-the-badge)](CHANGELOG.md)
[![Skills](https://img.shields.io/badge/Skills-41-6366f1?style=for-the-badge)](docs/inventory/skills-inventory.md)
[![Python](https://img.shields.io/badge/Python-3.10+-3b82f6?style=for-the-badge&logo=python&logoColor=white)](skills/science_skills_common/pyproject.toml)
[![CI](https://img.shields.io/github/actions/workflow/status/jianga0801-ui/science/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/jianga0801-ui/science/actions/workflows/ci.yml)

<br/>

[English](README.md) · **简体中文**

[快速开始](#-快速开始) · [41 个技能一览](#-技能目录41-个) · [工作原理](#-工作原理) · [网络配置](#-网络-profile-与可选代理) · [本地体检](#-science-doctor-与仓库自检) · [参与贡献](#-参与贡献)

</div>

---

**Science Skills** 是一个完全开源的通用科研 Agent 技能库，内置 **41 个技能**，让 AI 编程与科研助手（**Claude Code、Codex、Cursor、Dify、LangGraph** 等）能够以更稳定、对中国大陆网络更友好的方式调用主流科研数据库与模型——覆盖生命科学、药物化学、临床研究、学术文献及数字人文/古碑铭研究。

> [!NOTE]
> Science Skills **不替代**上游科研数据库本身。它提供结构化 Agent 指令（`SKILL.md`）、带限流的 Python 脚本、国内网络优化配置、中文查询归一化、标准 BibTeX 引用与本地诊断工具，让调用更可靠、可复现，并完整保留上游标识符与署名。

---

## ✨ 核心特性

<table>
  <tr>
    <td width="50%">
      <h4>🔬 41 个跨学科科研技能</h4>
      覆盖文献检索、蛋白与三维结构、基因组与变异、通路与本体、药物化学与临床试验，以及古拉丁语/古希腊语碑铭修复（Aeneas / Ithaca）。内置 34 份标准 <code>citation.bib</code> 学术引用文件。
    </td>
    <td width="50%">
      <h4>🌏 国内网络优先设计</h4>
      通过 <code>base</code>、<code>china</code>（默认）、<code>enterprise</code> 三套网络 profile 将官方 API 与下载镜像解耦——内置 PDBJ 镜像加速、Europe PMC 自动回退、透明 gzip 解压与套餐门禁 429 快速失败。
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h4>🇨🇳 中文科研查询归一化</h4>
      为 12 个核心数据库内置规则化中译英归一化器（PubMed、PDB、UniProt、AlphaFold、PubChem、ChEMBL、OpenAlex、openFDA、Ensembl、ClinVar、dbSNP、gnomAD），中文提问直接转为规范英文检索式。
    </td>
    <td width="50%">
      <h4>🛡️ 安全合规与跨平台优先</h4>
      优先支持 Windows PowerShell 并兼顾 macOS/Linux；提供跨进程文件锁、代理凭证脱敏、双平台 <code>credentials</code> 安全密钥协议、集中式 <code>.licenses/</code> 许可记录以及绝不泄露密钥的 <code>science_doctor.py</code>。
    </td>
  </tr>
</table>

---

## 🧭 工作原理

```mermaid
flowchart LR
    U["科研人员 / AI Agent<br/>(Claude Code · Codex · Cursor · Dify · LangGraph)"] --> S["SKILL.md + 中文归一化<br/>中文科研问题 → 规范英文检索式 / 标准 ID"]
    S --> C["science_skills_common<br/>HttpClient · 跨进程限流 · 透明 Gzip · 凭证脱敏"]
    P["网络 Profile<br/>china (默认) · base · enterprise"] -.-> C
    C --> API["官方科研数据库 API<br/>PubMed · UniProt · OpenAlex · Ensembl · ChEMBL · Open Targets ..."]
    C --> MIR["配置化镜像与备选源<br/>PDBJ 镜像 · Europe PMC 回退 · 本地 GTF 缓存"]
```

---

## 🚀 快速开始

### 1. 克隆并安装共享包

```powershell
# 克隆仓库
git clone https://github.com/jianga0801-ui/science.git
cd science

# 安装共享 HTTP 与网络配置包
python -m pip install .\skills\science_skills_common
```

<details>
<summary><b>macOS / Linux / Git Bash 安装命令与 Agent 技能目录</b></summary>

```bash
git clone https://github.com/jianga0801-ui/science.git
cd science
python -m pip install ./skills/science_skills_common
```

将 `skills/` 复制到对应 AI Agent 的技能或插件目录，重启终端即可生效：
- **Claude Code**：`~/.claude/plugins/`（Windows：`%USERPROFILE%\.claude\plugins\`）
- **Codex / Cursor / `.agents`**：`~/.agents/skills/`（Windows：`%USERPROFILE%\.agents\skills\`）

完整安装步骤见 [docs/install-guide.md](docs/install-guide.md)。

</details>

### 2. 运行本地环境体检

```powershell
# 仅本地检查（不访问外网）
python tools/science_doctor.py --no-network

# 全面诊断（含 PubMed 与 PDBJ 连通性探测）
python tools/science_doctor.py
```

### 3. 离线体验中文查询归一化

不发起任何网络请求，直接预览中文科研问题如何转为规范英文检索式：

```powershell
python skills/pubmed_database/scripts/pubmed_api.py normalize --query "肺癌免疫治疗综述"
python skills/pdb_database/scripts/pdb_query_normalizer.py --query "人源蛋白酶晶体结构"
```

> [!TIP]
> 默认网络 profile 已是 **`china`**，中国大陆用户无需额外配置，即可直接享受 PDBJ 下载加速、Europe PMC 备选回退与国内 PyPI 镜像。

---

## 📚 技能目录（41 个）

完整网络依赖与脚本清单：[docs/inventory/skills-inventory.md](docs/inventory/skills-inventory.md)

<details open>
<summary><b>🧬 基因组、变异与调控（13 个）</b></summary>

| 技能 | 领域与用途 | 特色能力 |
|---|---|---|
| [`alphagenome_single_variant_analysis`](skills/alphagenome_single_variant_analysis/SKILL.md) | 单变异调控效应分析与可视化 | 支持 `--gtf_path` / `ALPHAGENOME_GTF_PATH` 本地 GTF、模糊组织名匹配 |
| [`alphagenome_variant_impact_score`](skills/alphagenome_variant_impact_score/SKILL.md) | AlphaGenome AVI 变异打分与 VCF 注释 | 饱和突变窗口扫描、GENCODE v46 剪接位点查询 |
| [`alphagenome_atlas_website_links`](skills/alphagenome_atlas_website_links/SKILL.md) | AlphaGenome Atlas 网页深度链接 | 多模态过滤与 Ref vs. Alt 轨道对比链接 |
| [`ensembl_database`](skills/ensembl_database/SKILL.md) | 基因、转录本、VEP 与 ID 转换 | 内置中文归一化 |
| [`clinvar_database`](skills/clinvar_database/SKILL.md) | 临床变异致病性证据检索 | 内置中文归一化 |
| [`dbsnp_database`](skills/dbsnp_database/SKILL.md) | rsID 与短变异群体注释 | 内置中文归一化 |
| [`gnomad_database`](skills/gnomad_database/SKILL.md) | 群体等位基因频率与基因约束指标 | 内置中文归一化 |
| [`gtex_database`](skills/gtex_database/SKILL.md) | 组织基因表达与 eQTL 检索 | GTEx v2 API |
| [`encode_ccres_database`](skills/encode_ccres_database/SKILL.md) | ENCODE / SCREEN 顺式调控元件 | GraphQL + Portal API |
| [`jaspar_database`](skills/jaspar_database/SKILL.md) | 转录因子结合 Motif 矩阵 | JASPAR REST v1 |
| [`unibind_database`](skills/unibind_database/SKILL.md) | 转录因子直接结合位点（TFBS） | UniBind API |
| [`ucsc_conservation_and_tfbs`](skills/ucsc_conservation_and_tfbs/SKILL.md) | 进化保守性与 TFBS Track | UCSC Genome Browser API |
| [`ncbi_sequence_fetch`](skills/ncbi_sequence_fetch/SKILL.md) | 核酸/蛋白序列拉取与 CDS 翻译 | 透明 gzip 响应解压 |

</details>

<details>
<summary><b>🧪 蛋白质与结构生物学（10 个）</b></summary>

| 技能 | 领域与用途 | 特色能力 |
|---|---|---|
| [`uniprot_database`](skills/uniprot_database/SKILL.md) | 蛋白注释、ID Mapping 与 SPARQL | 内置中文归一化 |
| [`pdb_database`](skills/pdb_database/SKILL.md) | 三维结构检索与 mmCIF/PDB 下载 | 中文归一化 + PDBJ 镜像自动回退 |
| [`alphafold_database_fetch_and_analyze`](skills/alphafold_database_fetch_and_analyze/SKILL.md) | AlphaFold DB 预测结构、pLDDT 与 PAE 分析 | 内置中文归一化 |
| [`foldseek_structural_search`](skills/foldseek_structural_search/SKILL.md) | 高速三维结构相似性搜索 | Foldseek Web API |
| [`interpro_database`](skills/interpro_database/SKILL.md) | 蛋白家族、结构域与功能位点注释 | EMBL-EBI InterPro API |
| [`human_protein_atlas_database`](skills/human_protein_atlas_database/SKILL.md) | 组织与亚细胞蛋白表达图谱 | 统一使用最新 `proteinatlas.org` |
| [`string_database`](skills/string_database/SKILL.md) | 蛋白互作网络与功能富集 | STRING REST API |
| [`protein_sequence_msa`](skills/protein_sequence_msa/SKILL.md) | 蛋白多序列比对 | EMBL-EBI Clustal Omega |
| [`protein_sequence_similarity_search`](skills/protein_sequence_similarity_search/SKILL.md) | 序列同源与远缘同源检索 | UniProt BLAST &amp; MMseqs2 |
| [`pymol`](skills/pymol/SKILL.md) | 本地 PyMOL 结构可视化脚本指导 | 含 CA-only 结构的 `cartoon_trace` 配方 |

</details>

<details>
<summary><b>📖 学术文献检索（5 个）</b></summary>

| 技能 | 领域与用途 | 特色能力 |
|---|---|---|
| [`pubmed_database`](skills/pubmed_database/SKILL.md) | 生物医学文献检索、摘要与跨库关联 | 中文归一化 + Europe PMC 自动回退 |
| [`literature_search_openalex`](skills/literature_search_openalex/SKILL.md) | 学术图谱、引用分析与开放获取 PDF | 中文归一化、无 key 开箱即用、429 套餐门禁快速中止 |
| [`literature_search_europepmc`](skills/literature_search_europepmc/SKILL.md) | Europe PMC 文献与开放全文 | REST Webservices |
| [`literature_search_arxiv`](skills/literature_search_arxiv/SKILL.md) | arXiv 预印本、PDF 与 TeX 源码下载 | 完整查询语法参考 |
| [`literature_search_biorxiv`](skills/literature_search_biorxiv/SKILL.md) | bioRxiv / medRxiv 预印本检索 | 按日期区间与 DOI 检索 |

</details>

<details>
<summary><b>💊 化学、药物与临床研究（5 个）</b></summary>

| 技能 | 领域与用途 | 特色能力 |
|---|---|---|
| [`pubchem_database`](skills/pubchem_database/SKILL.md) | 化合物、理化性质、安全信息与相似性检索 | 中文归一化 + InChI POST 解析 |
| [`chembl_database`](skills/chembl_database/SKILL.md) | 生物活性、小分子与靶标关系 | 内置中文归一化 |
| [`opentargets_database`](skills/opentargets_database/SKILL.md) | 靶点-疾病证据图谱与候选药物 | 支持 MONDO/EFO ID 与 `get-disease-drugs --min-stage` |
| [`openfda_database`](skills/openfda_database/SKILL.md) | FDA 药品、不良事件、标签与 NDC 查询 | 中文归一化 + 停产 NDC 兜底配方 |
| [`clinical_trials_database`](skills/clinical_trials_database/SKILL.md) | ClinicalTrials.gov v2 临床试验与入排条件 | 结构化试验 Schema |

</details>

<details>
<summary><b>🕸️ 通路与本体（3 个）· 🏛️ 数字人文（1 个）· ⚙️ 公共与工程工具（4 个）</b></summary>

| 分类 | 技能 | 说明 |
|---|---|---|
| 通路与本体 | [`reactome_database`](skills/reactome_database/SKILL.md) | Reactome 通路富集、层级查询与导图（`svg`/`jpg`/`png`） |
| 通路与本体 | [`quickgo_database`](skills/quickgo_database/SKILL.md) | Gene Ontology (GO) 与 ECO 注释查询 |
| 通路与本体 | [`embl_ebi_ols`](skills/embl_ebi_ols/SKILL.md) | 生物医学本体术语检索（OLS4） |
| 数字人文 | [`predictingthepast`](skills/predictingthepast/SKILL.md) | 古拉丁语（**Aeneas**）与古希腊语（**Ithaca**）碑铭修复、断代、地理溯源与平行文本检索 |
| 公共与工程工具 | [`science_skills_common`](skills/science_skills_common/SKILL.md) | 共享 `HttpClient`、网络 profile、跨进程限流与中文查询策略 |
| 公共与工程工具 | [`credentials`](skills/credentials/SKILL.md) | 零泄露 API 密钥验证与终端隐藏输入写入协议（**Windows PowerShell + bash**） |
| 公共与工程工具 | [`uv`](skills/uv/SKILL.md) | 轻量 Python 隔离依赖执行环境配置 |
| 公共与工程工具 | [`workflow_skill_creator`](skills/workflow_skill_creator/SKILL.md) | 科研工作流技能脚手架与安装落盘指南 |

</details>

---

## 🌐 网络 Profile 与可选代理

网络配置采用 **`base + overlay`** 架构（位于 `config/network_profiles/`，可用 `python tools/merge_profiles.py` 重新合成）：

| Profile | 策略说明 | 适用场景 |
|---|---|---|
| `china` *（默认）* | 官方 API 优先 + PDBJ 下载镜像 + Europe PMC 备选回退 + 清华/阿里云 PyPI 镜像 | 中国大陆环境（开箱即用） |
| `base` | 仅使用官方源，不做镜像改写 | 海外或畅通网络环境 |
| `enterprise` | 内网/私有镜像模板，通过 `SCIENCE_NETWORK_PROFILE_DIR` 挂载自定义配置 | 机构/企业内网环境 |

```powershell
# 切换网络 profile（PowerShell）
$env:SCIENCE_NETWORK_PROFILE = "base"

# 可选代理（优先级：SCIENCE_PROXY > HTTPS_PROXY > HTTP_PROXY）
$env:SCIENCE_PROXY = "http://127.0.0.1:7890"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_NETWORK_PROFILE="base"
export SCIENCE_PROXY="http://127.0.0.1:7890"
```

> [!IMPORTANT]
> 请勿在聊天窗口或日志中粘贴代理凭证或 API Key。需要配置密钥时请遵循 [`credentials`](skills/credentials/SKILL.md) 协议通过终端安全写入 `.env`；`science_doctor.py` 仅检测存在性，绝不打印密钥值。

---

## 🩺 Science Doctor 与仓库自检

```powershell
python tools/science_doctor.py --no-network   # 快速离线 JSON 诊断
python tools/science_doctor.py --auto-heal    # 自动安装缺失的 uv 并配置国内镜像
python tools/release_check.py                 # 校验 41 个技能元数据、profile、适配器与文档
python -m unittest discover -s tests -v       # 运行全套单元测试（119 项）
```

---

## 🤖 Agent 兼容性

所有适配器均位于 `adapters/`，只做薄层声明，不复制任何业务逻辑：

| Agent / 框架 | 适配说明 | 集成方式 |
|---|---|---|
| **Claude Code** | [`adapters/claude-code/`](adapters/claude-code/README.md) | 原生插件 / `skills/` 目录发现 |
| **Codex** | [`adapters/codex/`](adapters/codex/README.md) | 直接加载仓库 `skills/` 结构 |
| **Cursor** | [`adapters/cursor/`](adapters/cursor/README.md) | 项目规则指向 `skills/` |
| **Dify** | [`adapters/dify/`](adapters/dify/README.md) | 按需映射为外部工具 |
| **LangGraph** | [`adapters/langgraph/`](adapters/langgraph/README.md) | 将技能脚本组合为图节点 |

---

## ⚖️ 合规、上游署名与许可证

- **第三方数据库条款与 `.licenses/`**：使用者需自行遵守各数据源的使用条款、速率限制与引用要求（详见 [docs/inventory/data-source-license-matrix.md](docs/inventory/data-source-license-matrix.md)）。各技能首次使用生成的许可确认记录集中存放在工作区根目录 `.licenses/<skill_name>_LICENSE.txt`（已加入 `.gitignore`）。
- **上游署名**：本项目派生自 [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills)（代码：Apache-2.0；提示文本：CC-BY-4.0），完整署名与修改说明见 [NOTICE](NOTICE)。**本项目不是 Google 官方产品。**
- **许可证**：[Apache License 2.0](LICENSE) · Copyright 2026 Jinxiao Wang。

---

## 🤝 参与贡献

欢迎提交 Issue 与 Pull Request！详见 [CONTRIBUTING.md](CONTRIBUTING.md)、[SECURITY.md](SECURITY.md)、[docs/troubleshooting.md](docs/troubleshooting.md) 与 [CHANGELOG.md](CHANGELOG.md)。

<div align="center">
  <sub>如果这个项目对你的科研工作流有帮助，欢迎在 GitHub 点一个 ⭐！</sub>
</div>
