# Claude Code Adapter

Claude Code reads each `SKILL.md` from `skills/` and uses `metadata.json` plus `config/package_manifest.json` for package identity and skill metadata.

This adapter is a thin mapping layer. It does not fork or rewrite the underlying skills.
