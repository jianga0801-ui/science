"""Rule-based Chinese-to-OpenAlex academic query normalization.

Translates common Chinese academic concepts, disciplines, and research terms
into standard English, filters out Chinese stop phrases, and builds English
scholarly search keywords.
"""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedOpenAlexQuery", "contains_chinese", "normalize_openalex_query"]

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


@dataclasses.dataclass(frozen=True)
class NormalizedOpenAlexQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


# Academic concept and discipline mappings
_CONCEPT_RULES: tuple[tuple[str, str, str], ...] = (
    ("人工智能技术", "artificial intelligence", "concept_ai"),
    ("人工智能", "artificial intelligence", "concept_ai"),
    ("大语言模型", "large language model", "concept_llm"),
    ("深度学习", "deep learning", "concept_dl"),
    ("机器学习", "machine learning", "concept_ml"),
    ("神经网络", "neural network", "concept_nn"),
    ("大模型", "large language model", "concept_llm"),
    ("基因编辑", "CRISPR gene editing", "concept_crispr"),
    ("肿瘤免疫", "cancer immunotherapy", "concept_cancer_immunotherapy"),
    ("癌症免疫", "cancer immunotherapy", "concept_cancer_immunotherapy"),
    ("药物研发", "drug discovery", "concept_drug_discovery"),
    ("药物发现", "drug discovery", "concept_drug_discovery"),
    ("新冠肺炎", "COVID-19", "concept_covid"),
    ("新冠病毒", "SARS-CoV-2", "concept_sars_cov_2"),
    ("气候变化", "climate change", "concept_climate"),
    ("基因组学", "genomics", "concept_genomics"),
    ("蛋白质组学", "proteomics", "concept_proteomics"),
    ("区块链", "blockchain", "concept_blockchain"),
    ("肿瘤", "cancer", "concept_cancer"),
    ("癌症", "cancer", "concept_cancer"),
    ("新冠", "COVID-19", "concept_covid"),
    ("人类", "human", "concept_human"),
    ("小鼠", "mouse", "concept_mouse"),
    ("大鼠", "rat", "concept_rat"),
    ("酵母", "yeast", "concept_yeast"),
    ("果蝇", "drosophila", "concept_drosophila"),
    ("线虫", "C. elegans", "concept_celegans"),
)

# Academic modifiers and methodologies
_MODIFIER_RULES: tuple[tuple[str, str, str], ...] = (
    ("系统综述", "systematic review", "mod_systematic_review"),
    ("作用机制", "mechanism", "mod_mechanism"),
    ("应用研究", "application", "mod_application"),
    ("临床试验", "clinical trial", "mod_clinical_trial"),
    ("机制", "mechanism", "mod_mechanism"),
    ("治疗", "therapy", "mod_therapy"),
    ("诊治", "diagnosis and treatment", "mod_diagnosis_treatment"),
    ("诊断", "diagnosis", "mod_diagnosis"),
    ("应用", "application", "mod_application"),
    ("综述", "review", "mod_review"),
    ("疗法", "therapy", "mod_therapy"),
)

_ALL_RULES: tuple[tuple[str, str, str], ...] = tuple(
    sorted(
        _CONCEPT_RULES + _MODIFIER_RULES,
        key=lambda x: len(x[0]),
        reverse=True,
    )
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_openalex_query(query: str) -> NormalizedOpenAlexQuery:
  """Normalize Chinese OpenAlex academic query into standard English.

  English queries are returned unchanged. Chinese queries are translated using
  rules, filtering out academic stop words and retaining English tokens.
  """
  original = query.strip()
  if not contains_chinese(original):
    return NormalizedOpenAlexQuery(
        original=original,
        query=original,
        language="en",
        changed=False,
    )

  parts: list[str] = []
  applied: list[str] = []
  matched_char_spans: list[tuple[int, int]] = []

  # Match academic phrases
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

  # Extract non-Chinese word tokens
  for match in re.finditer(r"[a-zA-Z0-9_\-\*\:]+", original):
    t_start, t_end = match.span()
    overlaps = False
    for m_start, m_end in matched_char_spans:
      if not (t_end <= m_start or t_start >= m_end):
        overlaps = True
        break
    if not overlaps:
      token = match.group(0)
      if token.upper() not in ("AND", "OR", "NOT") and token not in parts:
        parts.append(token)

  # Check stop phrases to prevent them being translated or treated as raw terms
  # Note: they are implicitly skipped since they are CJK characters and not in our rules,
  # but if there are leftover CJK segments not matched, we just drop them.

  if not parts:
    # Default fallback to academic research if all terms got filtered
    parts.append("research")

  normalized_str = " ".join(parts)
  return NormalizedOpenAlexQuery(
      original=original,
      query=normalized_str,
      language="zh",
      changed=True,
      applied_rules=tuple(applied),
  )
