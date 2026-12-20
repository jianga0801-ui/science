"""Conservative Chinese-to-dbSNP identifier normalization."""

from __future__ import annotations

import dataclasses
import re

__all__ = ["NormalizedDbSnpQuery", "contains_chinese", "normalize_dbsnp_rsid", "normalize_dbsnp_hgvs"]


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_RSID_RE = re.compile(r"\brs\d+\b", re.IGNORECASE)
_HGVS_RE = re.compile(r"\b(?:N[CGMRP]|XM|XR|NM|NP)_\d+(?:\.\d+)?:[cgmnpr]\.[^\s，。；;]+", re.IGNORECASE)


@dataclasses.dataclass(frozen=True)
class NormalizedDbSnpQuery:
  original: str
  query: str
  language: str
  changed: bool
  applied_rules: tuple[str, ...] = ()


def contains_chinese(text: str) -> bool:
  return bool(_CJK_RE.search(text))


def normalize_dbsnp_rsid(query: str) -> NormalizedDbSnpQuery:
  original = query.strip()
  if not original:
    return NormalizedDbSnpQuery(original, "", "en", False)
  match = _RSID_RE.search(original)
  if match:
    rsid = match.group(0).lower()
    return NormalizedDbSnpQuery(
        original, rsid, "zh" if contains_chinese(original) else "en",
        rsid != original, ("rsid_token",)
    )
  return NormalizedDbSnpQuery(
      original, original, "zh" if contains_chinese(original) else "en", False
  )


def normalize_dbsnp_hgvs(query: str) -> NormalizedDbSnpQuery:
  original = query.strip()
  if not original:
    return NormalizedDbSnpQuery(original, "", "en", False)
  match = _HGVS_RE.search(original)
  if match:
    hgvs = match.group(0)
    return NormalizedDbSnpQuery(
        original, hgvs, "zh" if contains_chinese(original) else "en",
        hgvs != original, ("hgvs_token",)
    )
  return NormalizedDbSnpQuery(
      original, original, "zh" if contains_chinese(original) else "en", False
  )
