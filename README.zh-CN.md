# Science Skills

> 面向通用科研工作流的开源 Agent 技能库（覆盖生命科学、化学药物、临床试验、学术文献与数字人文/古碑铭研究），内置国内网络感知、中文查询归一化与本地诊断工具。

**语言**：[English](README.md) | 简体中文（本页）

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-green.svg)](CHANGELOG.md)
[![Skills](https://img.shields.io/badge/skills-41-blue.svg)](docs/inventory/skills-inventory.md)

Science Skills 是一个完全开源的通用科研 Agent 技能库，内置 **41 个**科研数据库与模型技能，让 AI 编程或科研助手（Claude Code、Codex、Cursor、Dify、LangGraph 等）能够以**更可靠、对中国大陆网络更友好**的方式访问科研资源——涵盖文献检索、蛋白与结构、基因组与变异、通路与本体、药物化学、临床试验以及古拉丁语/古希腊语碑铭修复（`predictingthepast`）等场景。

它**不**替代上游数据库本身，而是提供本地 Agent 指令、脚本、网络 profile、中文查询归一化、诊断工具与元数据，使调用更稳定、更一致，并完整保留上游标识符与署名信息。

---

## 目录

1. [包含内容](#包含内容)
2. [安装](#安装)
3. [快速开始](#快速开始)
4. [网络 Profile](#网络-profile)
5. [可选代理](#可选代理)
6. [Science Doctor 本地体检](#science-doctor-本地体检)
7. [Agent 兼容性](#agent-兼容性)
8. [第三方数据库使用条款](#第三方数据库使用条款)
9. [上游署名](#上游署名)
10. [参与贡献](#参与贡献)
11. [许可证](#许可证)
12. [免责声明](#免责声明)

---

## 包含内容

| 组件 | 具体内容 |
|---|---|
| 技能（41 个） | 文献（`pubmed`、`openalex`、`europepmc`、`arxiv`、`biorxiv`）；蛋白与结构（`uniprot`、`pdb`、`alphafold`、`foldseek`、`interpro`、`hpa`、`string`、`pymol`、`protein_sequence_msa`、`protein_sequence_similarity_search`）；基因组与调控（`ensembl`、`clinvar`、`dbsnp`、`gnomad`、`gtex`、`alphagenome_single_variant_analysis`、`alphagenome_variant_impact_score`、`alphagenome_atlas_website_links`、`encode_ccres`、`jaspar`、`unibind`、`ucsc_conservation_and_tfbs`、`ncbi_sequence_fetch`）；通路与本体（`reactome`、`quickgo`、`embl_ebi_ols`）；化学与临床（`pubchem`、`chembl`、`openfda`、`opentargets`、`clinical_trials`）；数字人文/古碑铭（`predictingthepast`：Aeneas 古拉丁语与 Ithaca 古希腊语）；公共与安全协议工具（`science_skills_common`、`credentials`、`uv`、`workflow_skill_creator`）。内置 34 份 `references/citation.bib` 标准学术引用文件。完整清单见 [docs/inventory/skills-inventory.md](docs/inventory/skills-inventory.md)。 |
| 网络 Profile | `china`（**内置默认值**，国内优化镜像 + Europe PMC 备选 + 国内 PyPI 镜像）、`base`（仅官方源）、`enterprise`（内网 / 私有镜像模板） |
| 适配器（5 个） | Codex、Claude Code、Cursor、Dify、LangGraph |
| 工具 | `science_doctor.py`（本地体检）、`release_check.py`（仓库自检）、`merge_profiles.py`（base + overlay 配置合成） |
| 中文查询归一化 | AlphaFold、ChEMBL、ClinVar、dbSNP、Ensembl、gnomAD、OpenAlex、openFDA、PDB、PubChem、PubMed、UniProt |

---

## 安装

1. 将技能文件放到你的 AI Agent 技能 / 插件目录：
   - **Claude Code（CLI 插件）**：放到 `~/.claude/plugins/`（Windows：`%USERPROFILE%\.claude\plugins\`）。
   - **Codex / Cursor / `.agents`**：将 `skills/` 复制到 `~/.agents/skills/`（Windows：`%USERPROFILE%\.agents\skills\`）或对应客户端的技能目录。
2. 在仓库根目录安装共享 Python 包：

```powershell
# Windows PowerShell / CMD
python -m pip install .\skills\science_skills_common
```

```bash
# macOS / Linux / Git Bash
python -m pip install ./skills/science_skills_common
```

3. 重启 AI 终端或重新扫描 skills，使其加载全部技能。

默认网络 profile 为 `china`，中国大陆用户开箱即用，无需额外配置。

如遇异常，可先运行本地体检：

```powershell
python tools/science_doctor.py
```

详细安装步骤与排障见 [docs/install-guide.md](docs/install-guide.md) 和 [docs/troubleshooting.md](docs/troubleshooting.md)。

---

## 快速开始

预览中文问题如何转成 PubMed 查询（不发起任何网络请求）：

```powershell
python skills/pubmed_database/scripts/pubmed_api.py normalize --query "肺癌免疫治疗综述"
```

预览 PDB 结构检索归一化：

```powershell
python skills/pdb_database/scripts/pdb_query_normalizer.py --query "人源蛋白酶晶体结构"
```

工作流调用第三方数据库时，请在下游笔记和报告中**保留原始标识符**（PMID、DOI、PDB ID、UniProt Accession、CID、NCT ID 等）——这是上游引用和署名的基础。

---

## 网络 Profile

Science Skills 把 API 查询与大文件下载镜像分开管理，并采用 `base + overlay` 架构（位于 `config/network_profiles/`）。

| Profile | 作用 |
|---|---|
| `china`（**内置默认值**） | 国内优化：API 查询优先官方源，选定大文件下载（如 PDB 坐标）使用 PDBJ 镜像，PubMed 支持 Europe PMC 备选回退，并配置国内 PyPI 镜像加速 `uv`。 |
| `base` | 仅使用官方源，不做镜像覆盖。适合海外或畅通网络环境。通过 `SCIENCE_NETWORK_PROFILE=base` 启用。 |
| `enterprise` | 企业/机构内网模板，可配合 `SCIENCE_NETWORK_PROFILE_DIR` 指向自定义私有地址配置。 |

切换方式：

```powershell
# PowerShell
$env:SCIENCE_NETWORK_PROFILE = "base"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_NETWORK_PROFILE="base"
```

详见 [config/network_profiles/README.md](config/network_profiles/README.md) 与 [docs/inventory/network-risk-matrix.md](docs/inventory/network-risk-matrix.md)。

---

## 可选代理

代理配置是**可选的**。HTTP 客户端依次检查 `SCIENCE_PROXY`、`HTTPS_PROXY`、`HTTP_PROXY`。

```powershell
# PowerShell
$env:SCIENCE_PROXY = "http://127.0.0.1:7890"
```

```bash
# macOS / Linux / Git Bash
export SCIENCE_PROXY="http://127.0.0.1:7890"
```

请勿在聊天、文档或日志中粘贴含凭证的私有代理。Science Doctor 只报告"是否配置"，绝不打印代理值。

---

## Science Doctor 本地体检

本地诊断工具，输出 Python / `uv` 版本、当前网络 profile、技能包元数据、`.env` 存在性、代理配置状态、临时锁文件可写性，以及（可选）PubMed / PDBJ 连通性探测。

```powershell
# 仅本地检查（不访问网络）
python tools/science_doctor.py --no-network

# 含网络探测
python tools/science_doctor.py
```

该工具**不读取 `.env` 内容**，**不打印任何密钥或代理值**。

---

## Agent 兼容性

仓库内置以下 5 类 Agent / 工作流适配声明：

- **Codex** —— `adapters/codex/`
- **Claude Code** —— `adapters/claude-code/`
- **Cursor** —— `adapters/cursor/`
- **Dify** —— `adapters/dify/`
- **LangGraph** —— `adapters/langgraph/`

技能本体为 Agent 无关的 Markdown + Python。

---

## 第三方数据库使用条款

Science Skills 仅提供自动化工具，**不拥有**任何第三方数据库的内容版权。使用本工具访问数据库时，请自行遵守各数据源的使用条款、速率限制、账号政策、引用要求与使用限制。各技能首次使用生成的许可确认记录统一集中存放在工作区根目录 `.licenses/<skill_name>_LICENSE.txt`（已加入 `.gitignore`）。

完整数据源许可矩阵：[docs/inventory/data-source-license-matrix.md](docs/inventory/data-source-license-matrix.md)。

**严禁**使用本工具绕过任何第三方速率限制或授权条款。

---

## 上游署名

本项目派生自 [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills)。

- 派生自上游的**代码**部分受 [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) 约束。
- 派生自上游的**提示文本**部分受 [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) 约束。

完整署名声明与修改记录见 `NOTICE`。

**本项目不是 Google 的官方产品。** Google LLC 不对本项目的质量、功能或下游使用承担任何责任。

---

## 参与贡献

欢迎提交 Issue 和 Pull Request。开发流程、测试命令与代码规范见 [CONTRIBUTING.md](CONTRIBUTING.md)。安全问题报告见 [SECURITY.md](SECURITY.md)。

如果本项目对你有帮助，欢迎点个 Star 让更多人看到。

---

## 许可证

[Apache License 2.0](LICENSE)。Copyright 2026 Jinxiao Wang。

---

## 免责声明

Science Skills 按"现状（AS IS）"提供，不附带任何形式的明示或暗示保证。作者不对因使用本软件而产生的任何直接或间接损害承担责任，包括但不限于科研数据丢失、第三方数据库账号暂停或业务中断。使用者自行承担使用本软件的全部风险。
