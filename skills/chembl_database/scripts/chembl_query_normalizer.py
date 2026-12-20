"""Conservative Chinese-to-ChEMBL search normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedChemblQuery", "contains_chinese", "normalize_chembl_query"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_TOKEN_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9-]{1,30}\b")


@dataclasses.dataclass(frozen=True)
class NormalizedChemblQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


_ENTITY_RULES: tuple[tuple[str, str, str], ...] = (
    ("阿司匹林", "Aspirin", "drug_aspirin"),
    ("乙酰水杨酸", "Aspirin", "drug_aspirin"),
    ("二甲双胍", "Metformin", "drug_metformin"),
    ("布洛芬", "Ibuprofen", "drug_ibuprofen"),
    ("紫杉醇", "Paclitaxel", "drug_paclitaxel"),
    ("吉非替尼", "Gefitinib", "drug_gefitinib"),
    ("伊马替尼", "Imatinib", "drug_imatinib"),
)

_CONCEPT_RULES: tuple[tuple[str, str, str], ...] = (
    ("抑制剂", "inhibitor", "concept_inhibitor"),
    ("激动剂", "agonist", "concept_agonist"),
    ("拮抗剂", "antagonist", "concept_antagonist"),
    ("靶点", "target", "concept_target"),
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_chembl_query(query: str) -> NormalizedChemblQuery:
  original = query.strip()
  if not original:
    return NormalizedChemblQuery(original, "", "en", False)
  if not contains_chinese(original):
    return NormalizedChemblQuery(original, original, "en", False)

  parts: list[str] = []
  applied: list[str] = []
  for phrase, value, rule_name in _ENTITY_RULES:
    if phrase in original:
      parts.append(value)
      applied.append(rule_name)
      break

  if not parts:
    for match in _TOKEN_RE.finditer(original):
      token = match.group(0)
      if token not in parts:
        parts.append(token)

    for phrase, value, rule_name in _CONCEPT_RULES:
      if phrase in original and value not in parts:
        parts.append(value)
        applied.append(rule_name)

  normalized = " ".join(parts) if parts else original
  return NormalizedChemblQuery(
      original=original,
      query=normalized,
      language="zh",
      changed=normalized != original,
      applied_rules=tuple(applied),
  )
