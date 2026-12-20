"""Conservative Chinese-to-ClinVar Entrez query normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedClinVarQuery", "contains_chinese", "normalize_clinvar_query"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_GENE_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9-]{1,20}\b")


@dataclasses.dataclass(frozen=True)
class NormalizedClinVarQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


_SIGNIFICANCE_RULES: tuple[tuple[str, str, str], ...] = (
    ("可能致病", "likely pathogenic[clinical_significance]", "likely_pathogenic"),
    ("致病", "pathogenic[clinical_significance]", "pathogenic"),
    ("良性", "benign[clinical_significance]", "benign"),
)

_DISEASE_RULES: tuple[tuple[str, str, str], ...] = (
    ("乳腺癌", '"breast cancer"', "disease_breast_cancer"),
    ("肺癌", '"lung cancer"', "disease_lung_cancer"),
    ("卵巢癌", '"ovarian cancer"', "disease_ovarian_cancer"),
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_clinvar_query(query: str) -> NormalizedClinVarQuery:
  original = query.strip()
  if not original:
    return NormalizedClinVarQuery(original, "", "en", False)
  if not contains_chinese(original):
    return NormalizedClinVarQuery(original, original, "en", False)

  parts: list[str] = []
  applied: list[str] = []
  for match in _GENE_RE.finditer(original):
    token = match.group(0).upper()
    if token not in {"HGVS", "RS"}:
      parts.append(f"{token}[gene]")
      applied.append("gene_token")
      break

  for phrase, expression, rule_name in _DISEASE_RULES:
    if phrase in original:
      parts.append(expression)
      applied.append(rule_name)
      break

  for phrase, expression, rule_name in _SIGNIFICANCE_RULES:
    if phrase in original:
      parts.append(expression)
      applied.append(rule_name)
      break

  normalized = " AND ".join(parts) if parts else original
  return NormalizedClinVarQuery(
      original=original,
      query=normalized,
      language="zh",
      changed=normalized != original,
      applied_rules=tuple(applied),
  )
