"""Conservative Chinese-to-gnomAD query normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedGnomadGeneQuery", "contains_chinese", "normalize_gnomad_gene_query"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_GENE_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9-]{1,20}\b")


@dataclasses.dataclass(frozen=True)
class NormalizedGnomadGeneQuery:
  original: str
  gene_symbol: str
  language: str
  changed: bool
  consequence: str | None = None
  applied_rules: tuple[str, ...] = ()


_CONSEQUENCE_RULES: tuple[tuple[str, str, str], ...] = (
    ("错义", "missense", "consequence_missense"),
    ("missense", "missense", "consequence_missense"),
    ("功能缺失", "pLoF", "consequence_plof"),
    ("失功能", "pLoF", "consequence_plof"),
    ("截断", "pLoF", "consequence_plof"),
    ("LoF", "pLoF", "consequence_plof"),
    ("lof", "pLoF", "consequence_plof"),
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_gnomad_gene_query(query: str) -> NormalizedGnomadGeneQuery:
  original = query.strip()
  if not original:
    return NormalizedGnomadGeneQuery(original, "", "en", False)

  gene = ""
  for match in _GENE_RE.finditer(original):
    token = match.group(0)
    if token.lower() not in {"lof", "plof", "gene"}:
      gene = token.upper()
      break

  consequence = None
  applied: list[str] = []
  for phrase, value, rule_name in _CONSEQUENCE_RULES:
    if phrase in original:
      consequence = value
      applied.append(rule_name)
      break

  language = "zh" if contains_chinese(original) else "en"
  if language == "en" and not consequence and gene == original:
    return NormalizedGnomadGeneQuery(original, original, "en", False)

  return NormalizedGnomadGeneQuery(
      original=original,
      gene_symbol=gene or original,
      language=language,
      changed=(gene and gene != original) or consequence is not None,
      consequence=consequence,
      applied_rules=tuple(applied),
  )
