# Contributing to Science Skills

Thanks for your interest in contributing. This document covers the
day-to-day workflow for Science Skills.

**Language**: English (this page) | [简体中文请见底部](#中文简版)

---

## Ground rules

- Be respectful. See `CODE_OF_CONDUCT.md`.
- This project is licensed under Apache-2.0. By contributing, you agree
  that your contributions are licensed under the same terms (Apache-2.0
  inbound = outbound).
- Upstream attribution (Google DeepMind science-skills) must be preserved.
  Do not remove `NOTICE` or upstream license headers in derived files.
- Security issues: do not open a public issue. See `SECURITY.md`.

## What this repo welcomes

- Bug fixes and enhancements across all skills, adapters, and tools
  (`science_doctor.py`, `release_check.py`, `merge_profiles.py`).
- New scientific database skills, Chinese query normalizers, and agent adapters.
- Documentation improvements (English and Chinese), including the bilingual
  README and `docs/`.
- New tests covering existing or added code paths.
- Improvements to the `base`, `china`, and `enterprise` network profiles.

## What this repo does **not** accept

- Features that bypass third-party database rate limits, authentication
  policies, or licensing terms.
- Committed credentials, proxy URLs, or private tokens.

## Development setup

```powershell
# Clone
git clone https://github.com/jianga0801-ui/science.git
cd science

# Optional: create a virtualenv
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
# source .venv/bin/activate    # macOS / Linux

# Run the local diagnostic
python tools/science_doctor.py --no-network

# Run the repository sanity check
python tools/release_check.py

# Run tests
python -m unittest discover -s tests -v
```

## Pull request checklist

1. The PR description states the problem, the fix, and any user-visible
   change.
2. `python tools/release_check.py` returns status `ok`.
3. `python -m unittest discover -s tests -v` is green.
4. New code follows the surrounding style (2-space indent in Python here).
5. If user-visible behavior changes, both `README.md` and `README.zh-CN.md`
   are updated together — they must stay in sync.
6. If you touched a skill, its `metadata.json` still reflects reality
   (script list, `has_chinese_normalizer`, network sources).
7. No email addresses, proxy URLs, or API keys in any committed file.

## Bilingual documentation

`README.md` (English) and `README.zh-CN.md` (Chinese) must stay
synchronized. A PR that updates one is expected to update the other in
the same commit.

If you only speak one of the two languages, that's fine — submit your
side and explicitly say so in the PR. A maintainer or another contributor
will produce the translation before merge.

---

## 中文简版

欢迎贡献。本节提炼上文要点。

- 本项目采用 Apache-2.0 许可证。提交即表示同意以同样许可证授权。
- 必须保留对上游 `google-deepmind/science-skills` 的署名（`NOTICE`、
  代码许可证头），不可删除。
- 安全问题请按 `SECURITY.md` 私下报告，不要在公开 Issue 中披露。

欢迎贡献：
- 所有技能、适配器、网络 profile（`base` / `china` / `enterprise`）与工具的改进和 Bug 修复；
- 新增科研数据库技能、中文查询归一化与 Agent 适配；
- 双语文档与测试补充。

不接受：
- 任何绕过第三方数据库速率限制或授权条款的功能；
- 包含密钥、代理凭证等敏感信息的提交。

PR 自检清单见英文版"Pull request checklist"。中英文 README 必须同步更新。
