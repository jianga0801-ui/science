"""Conservative Chinese-to-Ensembl query normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedEnsemblGeneQuery", "contains_chinese", "normalize_ensembl_gene_query"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_GENE_TOKEN_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9-]{1,20}\b")


@dataclasses.dataclass(frozen=True)
class NormalizedEnsemblGeneQuery:
  original: str
  query: str
  language: str
  changed: bool
  species: str | None = None
  applied_rules: tuple[str, ...] = ()


_GENE_ALIASES: tuple[tuple[str, str, str], ...] = (
    ("p53", "TP53", "gene_tp53"),
    ("P53", "TP53", "gene_tp53"),
    ("肿瘤蛋白p53", "TP53", "gene_tp53"),
)

_SPECIES_RULES: tuple[tuple[str, str, str], ...] = (
    ("小鼠", "mouse", "species_mouse"),
    ("鼠", "mouse", "species_mouse"),
    ("人类", "human", "species_human"),
    ("人", "human", "species_human"),
)

_STOP_TOKENS = {
    "query",
    "gene",
    "protein",
    "human",
    "mouse",
}


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_ensembl_gene_query(query: str) -> NormalizedEnsemblGeneQuery:
  """Normalize Chinese gene lookup text into an Ensembl symbol and species."""
  original = query.strip()
  if not original:
    return NormalizedEnsemblGeneQuery(original, "", "en", False)
  if not contains_chinese(original):
    return NormalizedEnsemblGeneQuery(original, original, "en", False)

  applied: list[str] = []
  species = None
  for phrase, value, rule_name in _SPECIES_RULES:
    if phrase in original:
      species = value
      applied.append(rule_name)
      break

  symbol = ""
  for phrase, value, rule_name in _GENE_ALIASES:
    if phrase in original:
      symbol = value
      applied.append(rule_name)
      break

  if not symbol:
    for match in _GENE_TOKEN_RE.finditer(original):
      token = match.group(0)
      if token.lower() not in _STOP_TOKENS:
        symbol = token.upper()
        applied.append("gene_token")
        break

  if not symbol:
    symbol = original

  return NormalizedEnsemblGeneQuery(
      original=original,
      query=symbol,
      language="zh",
      changed=symbol != original or species is not None,
      species=species,
      applied_rules=tuple(applied),
  )
