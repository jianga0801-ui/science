"""Rule-based Chinese-to-PubChem chemical name normalization.

Translates common Chinese pharmaceutical and chemical names into standard English
names before PUG-REST API queries to prevent 404 or 400 errors.
"""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedPubChemQuery", "contains_chinese", "normalize_pubchem_query"]

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


@dataclasses.dataclass(frozen=True)
class NormalizedPubChemQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


# Standard chemical and drug name mappings
_CHEMICAL_RULES: tuple[tuple[str, str, str], ...] = (
    ("乙酰水杨酸", "Aspirin", "chem_aspirin"),
    ("对乙酰氨基酚", "Acetaminophen", "chem_acetaminophen"),
    ("红细胞生成素", "Erythropoietin", "chem_epo"),
    ("阿托伐他汀", "Atorvastatin", "chem_atorvastatin"),
    ("阿司匹林", "Aspirin", "chem_aspirin"),
    ("扑热息痛", "Acetaminophen", "chem_acetaminophen"),
    ("环丙沙星", "Ciprofloxacin", "chem_ciprofloxacin"),
    ("二氧化碳", "Carbon dioxide", "chem_co2"),
    ("青蒿素", "Artemisinin", "chem_artemisinin"),
    ("二甲双胍", "Metformin", "chem_metformin"),
    ("布洛芬", "Ibuprofen", "chem_ibuprofen"),
    ("多巴胺", "Dopamine", "chem_dopamine"),
    ("尼古丁", "Nicotine", "chem_nicotine"),
    ("咖啡因", "Caffeine", "chem_caffeine"),
    ("葡萄糖", "Glucose", "chem_glucose"),
    ("水杨酸", "Salicylic acid", "chem_salicylic_acid"),
    ("紫杉醇", "Paclitaxel", "chem_paclitaxel"),
    ("胰岛素", "Insulin", "chem_insulin"),
    ("青霉素", "Penicillin", "chem_penicillin"),
    ("乙醇", "Ethanol", "chem_ethanol"),
    ("酒精", "Ethanol", "chem_ethanol"),
    ("甲醇", "Methanol", "chem_methanol"),
    ("尿素", "Urea", "chem_urea"),
    ("水", "Water", "chem_water"),
)

_ALL_RULES: tuple[tuple[str, str, str], ...] = tuple(
    sorted(
        _CHEMICAL_RULES,
        key=lambda x: len(x[0]),
        reverse=True,
    )
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_pubchem_query(query: str) -> NormalizedPubChemQuery:
  """Normalize Chinese chemical/drug name into standard English.

  English queries are returned unchanged. Chinese names are mapped to
  known English names using the static rule list.
  """
  original = query.strip()
  if not contains_chinese(original):
    return NormalizedPubChemQuery(
        original=original,
        query=original,
        language="en",
        changed=False,
    )

  parts: list[str] = []
  applied: list[str] = []
  matched_char_spans: list[tuple[int, int]] = []

  for phrase, expression, rule_name in _ALL_RULES:
    occurrences = []
    start = 0
    while True:
      idx = original.find(phrase, start)
      if idx == -1:
        break
      occurrences.append((idx, idx + len(phrase)))
      start = idx + 1

    if not occurrences:
      continue

    non_contained = []
    for o_start, o_end in occurrences:
      # Specific boundary protection for single-character substance "水" (Water)
      # to prevent false matches in compound words like "疏水", "亲水", "水通道"
      if phrase == "水":
        # Check preceding character
        if o_start > 0:
          prev_char = original[o_start - 1]
          if _CJK_RE.match(prev_char) and prev_char not in ("和", "与", "或", "及"):
            char_covered = False
            for m_start, m_end in matched_char_spans:
              if m_start <= (o_start - 1) < m_end:
                char_covered = True
                break
            if not char_covered:
              continue

        # Check succeeding character
        if o_end < len(original):
          next_char = original[o_end]
          if _CJK_RE.match(next_char) and next_char not in ("和", "与", "或", "及", "的"):
            char_covered = False
            for m_start, m_end in matched_char_spans:
              if m_start <= o_end < m_end:
                char_covered = True
                break
            if not char_covered:
              continue

      contained = False
      for m_start, m_end in matched_char_spans:
        if m_start <= o_start and o_end <= m_end:
          contained = True
          break
      if not contained:
        non_contained.append((o_start, o_end))

    if non_contained and expression not in parts:
      parts.append(expression)
      applied.append(rule_name)
      matched_char_spans.extend(non_contained)

  # Join parts (For PubChem, only the first matched high-priority entity is returned to prevent multi-term spaces)
  if not parts:
    normalized_query = original
    applied_rules_tuple = ()
  else:
    normalized_query = parts[0]
    applied_rules_tuple = (applied[0],)

  return NormalizedPubChemQuery(
      original=original,
      query=normalized_query,
      language="zh",
      changed=True,
      applied_rules=applied_rules_tuple,
  )
