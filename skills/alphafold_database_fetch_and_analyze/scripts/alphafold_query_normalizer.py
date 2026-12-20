"""Conservative Chinese-to-AlphaFold UniProt accession normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedAlphaFoldQuery", "contains_chinese", "normalize_alphafold_uniprot_query"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_UNIPROT_RE = re.compile(r"\b(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9])\b")


@dataclasses.dataclass(frozen=True)
class NormalizedAlphaFoldQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


_ALIASES: tuple[tuple[str, str, str], ...] = (
    ("P53", "P04637", "alias_tp53"),
    ("p53", "P04637", "alias_tp53"),
    ("TP53", "P04637", "alias_tp53"),
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_alphafold_uniprot_query(query: str) -> NormalizedAlphaFoldQuery:
  original = query.strip()
  if not original:
    return NormalizedAlphaFoldQuery(original, "", "en", False)

  match = _UNIPROT_RE.search(original.upper())
  if match:
    accession = match.group(0)
    return NormalizedAlphaFoldQuery(
        original=original,
        query=accession,
        language="zh" if contains_chinese(original) else "en",
        changed=accession != original,
        applied_rules=("uniprot_accession",),
    )

  for phrase, accession, rule_name in _ALIASES:
    if phrase in original:
      return NormalizedAlphaFoldQuery(
          original=original,
          query=accession,
          language="zh" if contains_chinese(original) else "en",
          changed=accession != original,
          applied_rules=(rule_name,),
      )

  return NormalizedAlphaFoldQuery(
      original=original,
      query=original,
      language="zh" if contains_chinese(original) else "en",
      changed=False,
  )
