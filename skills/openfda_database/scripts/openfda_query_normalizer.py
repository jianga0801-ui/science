# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Conservative Chinese-to-openFDA query normalization.

This module translates common Chinese drug and medical terms into English
search terms suitable for the openFDA API. It intentionally covers only
well-known terms and does not guess at unknown Chinese input.
"""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedOpenFDAQuery", "contains_chinese", "normalize_openfda_query"]

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

_TOKEN_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_-]{1,50}\b")


@dataclasses.dataclass(frozen=True)
class NormalizedOpenFDAQuery:
  """Result of normalizing a user query for openFDA."""
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


_TERM_RULES: tuple[tuple[str, str, str], ...] = (
    ("药品不良反应", "adverse drug reaction", "adverse_drug_reaction"),
    ("药物召回", "drug recall", "drug_recall"),
    ("食品安全", "food safety", "food_safety"),
    ("医疗器械", "medical device", "medical_device"),
    ("临床试验", "clinical trial", "clinical_trial"),
    ("药物标签", "drug label", "drug_label"),
    ("药物短缺", "drug shortage", "drug_shortage"),
    ("兽药", "veterinary drug", "veterinary_drug"),
    ("不良反应", "adverse reaction", "adverse_reaction"),
    ("副作用", "side effect", "side_effect"),
    ("药物相互作用", "drug interaction", "drug_interaction"),
    ("过敏反应", "allergic reaction", "allergic_reaction"),
    ("过量", "overdose", "overdose"),
    ("中毒", "poisoning", "poisoning"),
    ("药品召回", "drug recall", "drug_recall"),
    ("医疗器械召回", "device recall", "device_recall"),
    ("食品召回", "food recall", "food_recall"),
    ("药品标签", "drug labeling", "drug_labeling"),
    ("适应症", "indication", "indication"),
    ("禁忌症", "contraindication", "contraindication"),
    ("警告", "warning", "warning"),
    ("剂量", "dosage", "dosage"),
    ("药物安全", "drug safety", "drug_safety"),
)

_KEYWORD_FALLBACKS: tuple[tuple[str, str], ...] = (
    ("新", "new"),
    ("最新", "latest"),
    ("治疗", "treatment"),
    ("诊断", "diagnosis"),
    ("预防", "prevention"),
    ("风险", "risk"),
    ("药物", "drug"),
    ("食品", "food"),
    ("设备", "device"),
)

_STOP_PHRASES = (
    "查一下",
    "查询",
    "查",
    "关于",
    "相关",
    "一下",
    "的",
    "帮我",
    "看看",
    "搜索",
)


def contains_chinese(text: str) -> bool:
  """Returns True if *text* contains any CJK Unified Ideograph."""
  return bool(_CJK_RE.search(text))


def normalize_openfda_query(query: str) -> NormalizedOpenFDAQuery:
  """Normalize Chinese user input into an English openFDA search query.

  English queries are returned unchanged. Chinese queries are converted using
  known term mappings and conservative fallback keywords.
  """
  original = query.strip()
  if not original:
    return NormalizedOpenFDAQuery(original, "", "en", False)
  if not contains_chinese(original):
    return NormalizedOpenFDAQuery(original, original, "en", False)

  parts: list[str] = []
  applied: list[str] = []
  matched_phrases: list[str] = []
  matched_char_spans: list[tuple[int, int]] = []

  for phrase, english, rule_name in _TERM_RULES:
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

    if non_contained:
      if english not in parts:
        parts.append(english)
      applied.append(rule_name)
      matched_phrases.append(phrase)
      matched_char_spans.extend(non_contained)

  fallback_terms = _fallback_keywords(original, matched_phrases)
  for term in fallback_terms:
    if term not in parts:
      parts.append(term)
  if fallback_terms:
    applied.append("keyword_fallback")

  for match in _TOKEN_RE.finditer(original):
    t_start, t_end = match.span()
    overlaps = False
    for m_start, m_end in matched_char_spans:
      if not (t_end <= m_start or t_start >= m_end):
        overlaps = True
        break
    if not overlaps:
      token = match.group(0)
      if token not in parts:
        parts.append(token)

  if not parts:
    parts.append("drug")
    applied.append("generic_fallback")

  return NormalizedOpenFDAQuery(
      original=original,
      query=" ".join(parts),
      language="zh",
      changed=True,
      applied_rules=tuple(applied),
  )


def _fallback_keywords(text: str, matched_phrases: list[str]) -> list[str]:
  remaining = text
  for phrase in matched_phrases + list(_STOP_PHRASES):
    remaining = remaining.replace(phrase, " ")

  terms: list[str] = []
  for phrase, english in _KEYWORD_FALLBACKS:
    if phrase in remaining and english not in terms:
      terms.append(english)
  return terms
