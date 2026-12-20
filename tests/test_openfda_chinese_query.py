import argparse
import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
OPENFDA_SCRIPTS = ROOT / "skills" / "openfda_database" / "scripts"


def _load_script_module(module_name: str):
  path = OPENFDA_SCRIPTS / f"{module_name}.py"
  spec = importlib.util.spec_from_file_location(module_name, path)
  module = importlib.util.module_from_spec(spec)
  sys.modules[module_name] = module
  spec.loader.exec_module(module)
  return module


class OpenFDAChineseQueryTest(unittest.TestCase):

  def setUp(self):
    self._original_modules = dict(sys.modules)

  def tearDown(self):
    for key in list(sys.modules.keys()):
      if key not in self._original_modules:
        del sys.modules[key]
      else:
        sys.modules[key] = self._original_modules[key]

  def test_chinese_adverse_drug_reaction_normalization(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("药品不良反应查询阿司匹林")
    self.assertTrue(result.changed)
    self.assertEqual(result.language, "zh")
    self.assertIn("adverse drug reaction", result.query)
    self.assertNotRegex(result.query, r"[\u4e00-\u9fff]")

  def test_english_input_passthrough(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("aspirin adverse events")
    self.assertFalse(result.changed)
    self.assertEqual(result.language, "en")
    self.assertEqual(result.query, "aspirin adverse events")

  def test_empty_input_handling(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("")
    self.assertFalse(result.changed)
    self.assertEqual(result.language, "en")
    self.assertEqual(result.query, "")

  def test_whitespace_only_input(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("   ")
    self.assertFalse(result.changed)
    self.assertEqual(result.language, "en")
    self.assertEqual(result.query, "")

  def test_contains_chinese_with_chinese_text(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    self.assertTrue(normalizer.contains_chinese("药品不良反应"))
    self.assertTrue(normalizer.contains_chinese("aspirin 药品"))

  def test_contains_chinese_without_chinese_text(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    self.assertFalse(normalizer.contains_chinese("aspirin"))
    self.assertFalse(normalizer.contains_chinese(""))
    self.assertFalse(normalizer.contains_chinese("123"))

  def test_returns_correct_structure(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("药物召回")
    self.assertIsInstance(result, normalizer.NormalizedOpenFDAQuery)
    self.assertEqual(result.original, "药物召回")
    self.assertTrue(result.changed)
    self.assertEqual(result.language, "zh")
    self.assertIn("drug recall", result.query)
    self.assertIsInstance(result.applied_rules, tuple)

  def test_known_term_drug_safety(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("药物安全")
    self.assertTrue(result.changed)
    self.assertIn("drug safety", result.query)

  def test_known_term_food_safety(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("食品安全")
    self.assertTrue(result.changed)
    self.assertIn("food safety", result.query)

  def test_fallback_keywords_extracts_terms(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("查一下新的治疗药物")
    self.assertTrue(result.changed)
    self.assertIn("new", result.query)
    self.assertIn("treatment", result.query)
    self.assertIn("drug", result.query)

  def test_generic_fallback_for_unknown_chinese(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("未知输入")
    self.assertTrue(result.changed)
    self.assertEqual(result.language, "zh")
    self.assertIn("drug", result.query)

  def test_all_exports_present(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    self.assertIn("NormalizedOpenFDAQuery", normalizer.__all__)
    self.assertIn("contains_chinese", normalizer.__all__)
    self.assertIn("normalize_openfda_query", normalizer.__all__)

  def test_cmd_search_normalizes_chinese_query_before_api_call(self):
    openfda_query = _load_script_module("openfda_query")
    captured = {}

    def fake_fetch(url):
      captured["url"] = url
      return {"meta": {"results": {"total": 0}}, "results": []}

    args = argparse.Namespace(
        category="drug",
        endpoint="event",
        search="药品不良反应",
        sort=None,
        limit=10,
        skip=0,
        api_key=None,
        output="unused_output.json",
    )

    with mock.patch.object(openfda_query, "_fetch", fake_fetch):
      with mock.patch.object(openfda_query, "_write_output"):
        openfda_query.cmd_search(args)

    self.assertIn("url", captured)
    import urllib.parse
    parsed = urllib.parse.parse_qs(urllib.parse.urlparse(captured["url"]).query)
    search_value = parsed.get("search", [""])[0]
    self.assertNotRegex(search_value, r"[\u4e00-\u9fff]")
    self.assertIn("adverse drug reaction", search_value)

  def test_mixed_chinese_english_preserves_english_tokens(self):
    normalizer = _load_script_module("openfda_query_normalizer")
    result = normalizer.normalize_openfda_query("药物召回 aspirin")
    self.assertTrue(result.changed)
    self.assertEqual(result.language, "zh")
    self.assertNotRegex(result.query, r"[\u4e00-\u9fff]")
    self.assertIn("drug recall", result.query)
    self.assertIn("aspirin", result.query)


if __name__ == "__main__":
  unittest.main()
