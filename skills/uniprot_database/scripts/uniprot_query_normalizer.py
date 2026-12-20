"""Rule-based Chinese-to-UniProt query normalization.

This module is intentionally conservative: it covers common Chinese biomedical
organism names, protein/gene names, reviewed status, and falls back to English
keywords instead of passing Chinese text directly to UniProt.
"""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedUniProtQuery", "contains_chinese", "normalize_uniprot_query"]

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


@dataclasses.dataclass(frozen=True)
class NormalizedUniProtQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


# Standard Taxonomy ID and Name mappings for UniProt
_ORGANISM_RULES: tuple[tuple[str, str, str], ...] = (
    ("秀丽隐杆线虫", "taxonomy_id:6239", "organism_celegans"),
    ("新型冠状病毒", "taxonomy_id:2697049", "organism_sars_cov_2"),
    ("新冠病毒", "taxonomy_id:2697049", "organism_sars_cov_2"),
    ("大肠杆菌", "taxonomy_id:562", "organism_ecoli"),
    ("酿酒酵母", "taxonomy_id:4932", "organism_yeast"),
    ("黑腹果蝇", "taxonomy_id:7227", "organism_drosophila"),
    ("拟南芥", "taxonomy_id:3702", "organism_arabidopsis"),
    ("小白鼠", "taxonomy_id:10090", "organism_mouse"),
    ("小老鼠", "taxonomy_id:10090", "organism_mouse"),
    ("大白鼠", "taxonomy_id:10116", "organism_rat"),
    ("大老鼠", "taxonomy_id:10116", "organism_rat"),
    ("人类", "taxonomy_id:9606", "organism_human"),
    ("斑马鱼", "taxonomy_id:7955", "organism_zebrafish"),
    ("果蝇", "taxonomy_id:7227", "organism_drosophila"),
    ("酵母", "taxonomy_id:4932", "organism_yeast"),
    ("小鼠", "taxonomy_id:10090", "organism_mouse"),
    ("大鼠", "taxonomy_id:10116", "organism_rat"),
    ("线虫", "taxonomy_id:6239", "organism_celegans"),
    ("新冠", "taxonomy_id:2697049", "organism_sars_cov_2"),
    ("人", "taxonomy_id:9606", "organism_human"),
)

# Common proteins/genes mapping
_PROTEIN_RULES: tuple[tuple[str, str, str], ...] = (
    ("生长激素", '"growth hormone"', "protein_growth_hormone"),
    ("红细胞生成素", "erythropoietin", "protein_erythropoietin"),
    ("免疫球蛋白", "immunoglobulin", "protein_immunoglobulin"),
    ("绿色荧光蛋白", "gfp", "protein_gfp"),
    ("淀粉样蛋白", "amyloid", "protein_amyloid"),
    ("水通道蛋白", "aquaporin", "protein_aquaporin"),
    ("转录因子", '"transcription factor"', "protein_transcription_factor"),
    ("血红蛋白", "hemoglobin", "protein_hemoglobin"),
    ("胶原蛋白", "collagen", "protein_collagen"),
    ("胰岛素", "insulin", "protein_insulin"),
    ("干扰素", "interferon", "protein_interferon"),
    ("角蛋白", "keratin", "protein_keratin"),
    ("肌动蛋白", "actin", "protein_actin"),
    ("激酶", "kinase", "protein_kinase"),
    ("磷酸酶", "phosphatase", "protein_phosphatase"),
    ("受体", "receptor", "protein_receptor"),
    ("配体", "ligand", "protein_ligand"),
    ("瘦素", "leptin", "protein_leptin"),
    ("抗体", "immunoglobulin", "protein_immunoglobulin"),
)

_REVIEWED_RULES: tuple[tuple[str, str, str], ...] = (
    ("人工审核", "reviewed:true", "reviewed_true"),
    ("已审核", "reviewed:true", "reviewed_true"),
    ("有审核", "reviewed:true", "reviewed_true"),
    ("审阅", "reviewed:true", "reviewed_true"),
    ("未审核", "reviewed:false", "reviewed_false"),
    ("非人工审核", "reviewed:false", "reviewed_false"),
)

# Pre-sort all static rules by Chinese phrase length descending at module level
_ALL_RULES: tuple[tuple[str, str, str], ...] = tuple(
    sorted(
        _REVIEWED_RULES + _ORGANISM_RULES + _PROTEIN_RULES,
        key=lambda x: len(x[0]),
        reverse=True,
    )
)

_STOP_PHRASES = (
    "查一下",
    "查询",
    "关于",
    "相关",
    "蛋白",
    "基因",
    "序列",
    "文献",
    "一下",
    "的",
    "一堆",
)

_KEYWORD_FALLBACKS: tuple[tuple[str, str], ...] = (
    ("结构", "structure"),
    ("突变", "mutation"),
    ("变异", "mutation"),
    ("相互作用", "interaction"),
    ("互作", "interaction"),
    ("通路", "pathway"),
    ("定位", "localization"),
    ("疾病", "disease"),
    ("活性", "activity"),
    ("功能", "function"),
)


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_uniprot_query(query: str) -> NormalizedUniProtQuery:
  """Normalize Chinese user input into an English UniProt query.

  English queries are returned unchanged. Chinese queries are converted to
  conservative UniProt syntax using standard taxonomy IDs, protein/gene names,
  reviewed status filters, and fallback keywords.
  """
  original = query.strip()
  if not contains_chinese(original):
    return NormalizedUniProtQuery(
        original=original,
        query=original,
        language="en",
        changed=False,
    )

  parts: list[str] = []
  applied: list[str] = []
  matched_phrases: list[str] = []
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
      # Specific safety filter for the single-character organism rule "人"
      # to prevent false matches with compound CJK words like "人工" or "任何"
      if phrase == "人":
        # Check preceding character
        if o_start > 0:
          prev_char = original[o_start - 1]
          if _CJK_RE.match(prev_char) and prev_char not in ("和", "与", "或", "及"):
            # Check if this preceding CJK character is already part of a matched rule span
            char_covered = False
            for m_start, m_end in matched_char_spans:
              if m_start <= (o_start - 1) < m_end:
                char_covered = True
                break
            if not char_covered:
              continue  # False positive: "人" is preceded by an unmatched CJK character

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
              continue  # False positive: "人" is followed by an unmatched CJK character

      # Span tracking containment check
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
      matched_phrases.append(phrase)
      matched_char_spans.extend(non_contained)

  # Check fallback keywords in remaining text
  fallback_terms = _fallback_keywords(original, matched_phrases)
  if fallback_terms:
    for term in fallback_terms:
      if term not in parts:
        parts.append(term)
    applied.append("keyword_fallback")

  # Extract non-Chinese word tokens and preserve them if they don't overlap with matched rules.
  # Allows colons (:) to support structured query values like "taxonomy_id:9606" without redundancy.
  for match in re.finditer(r"[a-zA-Z0-9_\-\*\:]+", original):
    t_start, t_end = match.span()
    overlaps = False
    for m_start, m_end in matched_char_spans:
      if not (t_end <= m_start or t_start >= m_end):
        overlaps = True
        break
    if not overlaps:
      token = match.group(0)
      # Skip standard logical Boolean query operators and prevent duplicates in query parts
      if token.upper() not in ("AND", "OR", "NOT") and token not in parts:
        parts.append(token)

  if not parts:
    # Fallback to general biological query term in UniProt
    parts.append("protein")
    applied.append("generic_protein_fallback")

  # Join parts with " AND " to match UniProt syntax requirements
  return NormalizedUniProtQuery(
      original=original,
      query=" AND ".join(parts),
      language="zh",
      changed=True,
      applied_rules=tuple(applied),
  )


def _fallback_keywords(text: str, matched_spans: list[str]) -> list[str]:
  remaining = text
  for phrase in matched_spans + list(_STOP_PHRASES):
    remaining = remaining.replace(phrase, " ")

  terms: list[str] = []
  for phrase, english in _KEYWORD_FALLBACKS:
    if phrase in remaining and english not in terms:
      terms.append(english)
  return terms
