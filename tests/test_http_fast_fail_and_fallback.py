"""Tests for fast_fail, fetch_with_fallback, merge_profiles wildcard, and get_api_url."""

import importlib
import os
import sys
import unittest
from unittest import mock


def _load_http_client():
  module_name = "skills.science_skills_common.http_client"
  if module_name in sys.modules:
    return importlib.reload(sys.modules[module_name])
  return importlib.import_module(module_name)


class FastFailTest(unittest.TestCase):
  """Test that fast_fail does not override explicitly passed parameters."""

  def test_fast_fail_does_not_override_explicit_max_retries(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1, fast_fail=True, max_retries=5)
    self.assertEqual(c.max_retries, 5)

  def test_fast_fail_does_not_override_explicit_timeout(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1, fast_fail=True, timeout=30.0)
    self.assertEqual(c.timeout, 30.0)

  def test_fast_fail_applies_defaults_when_not_explicit(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1, fast_fail=True)
    self.assertEqual(c.max_retries, http_client.FAST_FAIL_MAX_RETRIES)
    self.assertEqual(c.timeout, http_client.FAST_FAIL_TIMEOUT_SECS)
    self.assertEqual(c.backoff_max, http_client.FAST_FAIL_BACKOFF_MAX_SECS)

  def test_fast_fail_false_uses_normal_defaults(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1)
    self.assertEqual(c.max_retries, http_client.DEFAULT_MAX_RETRIES)
    self.assertEqual(c.timeout, http_client.DEFAULT_TIMEOUT_SECS)


class FetchWithFallbackKwargsTest(unittest.TestCase):
  """Test that fetch_with_fallback handles caller kwargs without conflict."""

  def test_fetch_with_fallback_timeout_override_no_typeerror(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1)
    seen = {}
    original_fetch = http_client.HttpClient.fetch

    def spy(self_client, url, **kwargs):
      seen.update(kwargs)
      return original_fetch(self_client, url, **kwargs)

    with mock.patch.object(http_client.HttpClient, "fetch", spy):
      try:
        c.fetch_with_fallback("https://example.com/a", timeout=30)
      except http_client.HttpError:
        pass
    self.assertEqual(seen.get("timeout"), 30)

  def test_fetch_with_fallback_max_retries_override_no_typeerror(self):
    http_client = _load_http_client()
    c = http_client.HttpClient("https://example.com", qps=1)
    seen = {}
    original_fetch = http_client.HttpClient.fetch

    def spy(self_client, url, **kwargs):
      seen.update(kwargs)
      return original_fetch(self_client, url, **kwargs)

    with mock.patch.object(http_client.HttpClient, "fetch", spy):
      try:
        c.fetch_with_fallback("https://example.com/a", max_retries=3)
      except http_client.HttpError:
        pass
    self.assertEqual(seen.get("max_retries"), 3)


class MergeProfileWildcardTest(unittest.TestCase):
  """Test that merge_profile correctly handles '*' wildcard in source_overrides."""

  @classmethod
  def setUpClass(cls):
    tools_dir = str(os.path.join(os.path.dirname(__file__), "..", "tools"))
    if tools_dir not in sys.path:
      sys.path.insert(0, tools_dir)
      cls._added_path = True
    else:
      cls._added_path = False
    import merge_profiles as _mp
    cls.merge_profiles = _mp

  @classmethod
  def tearDownClass(cls):
    if cls._added_path:
      tools_dir = str(os.path.join(os.path.dirname(__file__), "..", "tools"))
      try:
        sys.path.remove(tools_dir)
      except ValueError:
        pass

  def test_wildcard_applies_to_all_sources(self):
    base = {
        "sources": {
            "a": {"strategy": "x", "other": 1},
            "b": {"strategy": "x", "other": 2},
        }
    }
    overlay = {"source_overrides": {"*": {"strategy": "y"}}}
    out = self.merge_profiles.merge_profile(base, overlay)
    self.assertNotIn("*", out["sources"])
    self.assertEqual(out["sources"]["a"]["strategy"], "y")
    self.assertEqual(out["sources"]["b"]["strategy"], "y")
    self.assertEqual(out["sources"]["a"]["other"], 1)
    self.assertEqual(out["sources"]["b"]["other"], 2)

  def test_specific_override_does_not_affect_others(self):
    base = {
        "sources": {
            "a": {"strategy": "x"},
            "b": {"strategy": "x"},
        }
    }
    overlay = {"source_overrides": {"a": {"strategy": "z"}}}
    out = self.merge_profiles.merge_profile(base, overlay)
    self.assertEqual(out["sources"]["a"]["strategy"], "z")
    self.assertEqual(out["sources"]["b"]["strategy"], "x")

  def test_wildcard_and_specific_combined(self):
    base = {
        "sources": {
            "a": {"strategy": "x", "flag": False},
            "b": {"strategy": "x", "flag": False},
        }
    }
    overlay = {
        "source_overrides": {
            "*": {"strategy": "y"},
            "a": {"flag": True},
        }
    }
    out = self.merge_profiles.merge_profile(base, overlay)
    self.assertEqual(out["sources"]["a"]["strategy"], "y")
    self.assertTrue(out["sources"]["a"]["flag"])
    self.assertEqual(out["sources"]["b"]["strategy"], "y")
    self.assertFalse(out["sources"]["b"]["flag"])


class GetApiUrlTest(unittest.TestCase):
  """Test that get_api_url reads from the active network profile."""

  def test_get_api_url_returns_exact_profile_value(self):
    http_client = _load_http_client()
    http_client.clear_network_profile_cache()
    profile = http_client.load_network_profile()
    expected = profile["sources"]["pubmed"]["official_api"]
    result = http_client.get_api_url("pubmed", "https://NEVER")
    self.assertEqual(result, expected)

  def test_get_api_url_returns_fallback_on_missing_key(self):
    http_client = _load_http_client()
    http_client.clear_network_profile_cache()
    url = http_client.get_api_url("nonexistent_source_xyz", "https://fallback.example.com")
    self.assertEqual(url, "https://fallback.example.com")


if __name__ == "__main__":
  unittest.main()
