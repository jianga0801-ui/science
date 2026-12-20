import importlib.util
import pathlib
import sys
import unittest
from unittest import mock


ROOT = pathlib.Path(__file__).resolve().parents[1]
UNIPROT_SCRIPTS = ROOT / "skills" / "uniprot_database" / "scripts"


def _load_script_module(module_name: str):
  path = UNIPROT_SCRIPTS / f"{module_name}.py"
  spec = importlib.util.spec_from_file_location(module_name, path)
  module = importlib.util.module_from_spec(spec)
  sys.modules[module_name] = module
  spec.loader.exec_module(module)
  return module


class UniProtChineseQueryTest(unittest.TestCase):
  def setUp(self):
    self._original_modules = dict(sys.modules)

  def tearDown(self):
    # Restore sys.modules to prevent pollution across test methods
    for key in list(sys.modules.keys()):
      if key not in self._original_modules:
        del sys.modules[key]
      else:
        sys.modules[key] = self._original_modules[key]

  def test_normalizes_chinese_organism_and_protein(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result = normalizer.normalize_uniprot_query("人类 胰岛素 已审核")
    self.assertTrue(result.changed)
    self.assertEqual(result.language, "zh")
    self.assertIn("taxonomy_id:9606", result.query)
    self.assertIn("insulin", result.query)
    self.assertIn("reviewed:true", result.query)

  def test_normalizes_reviewed_status(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result = normalizer.normalize_uniprot_query("大鼠 未审核")
    self.assertTrue(result.changed)
    self.assertIn("taxonomy_id:10116", result.query)
    self.assertIn("reviewed:false", result.query)

  def test_mixed_chinese_english_preserves_english_tokens(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result = normalizer.normalize_uniprot_query("大老鼠 TP53 sequence")
    self.assertTrue(result.changed)
    self.assertIn("taxonomy_id:10116", result.query)
    self.assertIn("TP53", result.query)
    self.assertIn("sequence", result.query)

  def test_mixed_query_with_overlapping_english_word(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result = normalizer.normalize_uniprot_query("酵母 GFP 结构")
    self.assertTrue(result.changed)
    self.assertIn("taxonomy_id:4932", result.query)
    self.assertIn("GFP", result.query)
    self.assertIn("structure", result.query)

  def test_empty_or_whitespace_input(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result_empty = normalizer.normalize_uniprot_query("")
    self.assertFalse(result_empty.changed)
    self.assertEqual(result_empty.query, "")

    result_whitespace = normalizer.normalize_uniprot_query("   ")
    self.assertFalse(result_whitespace.changed)
    self.assertEqual(result_whitespace.query, "")

  def test_uniprot_tools_uses_normalized_query_before_api_call(self):
    uniprot_tools = _load_script_module("uniprot_tools")
    captured_urls = []

    def fake_fetch(url, *args, **kwargs):
      captured_urls.append(url)
      # Return a fake response with empty results so it doesn't crash
      mock_resp = mock.MagicMock()
      mock_resp.data = b'{"results": []}'
      mock_resp.headers = {}
      mock_resp.encoding = "utf-8"
      return mock_resp

    mock_client = mock.MagicMock()
    mock_client.fetch = fake_fetch
    with mock.patch.object(uniprot_tools, "get_client", return_value=mock_client):
      # search_proteins returns a generator, consume it to trigger fetch
      list(uniprot_tools.search_proteins("人类 胰岛素 已审核", limit=5))

    self.assertTrue(len(captured_urls) > 0)
    query_param = captured_urls[0]
    self.assertIn("taxonomy_id%3A9606", query_param)
    self.assertIn("insulin", query_param)
    self.assertIn("reviewed%3Atrue", query_param)

  def test_single_character_ren_does_not_false_positive(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    
    # Standalone "人" as organism human
    result_standalone = normalizer.normalize_uniprot_query("人 insulin")
    self.assertTrue(result_standalone.changed)
    self.assertIn("taxonomy_id:9606", result_standalone.query)
    self.assertIn("insulin", result_standalone.query)
    
    # Conjunction "和人"
    result_conjunction = normalizer.normalize_uniprot_query("大鼠和人")
    self.assertTrue(result_conjunction.changed)
    self.assertIn("taxonomy_id:10116", result_conjunction.query)
    self.assertIn("taxonomy_id:9606", result_conjunction.query)
    
    # False positive: "人工蛋白"
    result_artificial = normalizer.normalize_uniprot_query("人工蛋白")
    self.assertTrue(result_artificial.changed)
    self.assertNotIn("taxonomy_id:9606", result_artificial.query)
    
    # False positive: "任何蛋白"
    result_any = normalizer.normalize_uniprot_query("任何蛋白")
    self.assertTrue(result_any.changed)
    self.assertNotIn("taxonomy_id:9606", result_any.query)

  def test_mixed_structured_query_handles_complex_ands(self):
    normalizer = _load_script_module("uniprot_query_normalizer")
    result = normalizer.normalize_uniprot_query("taxonomy_id:9606 AND 胰岛素")
    self.assertTrue(result.changed)
    self.assertIn("taxonomy_id:9606", result.query)
    self.assertIn("insulin", result.query)
    # Ensure no redundant or double ANDs like "AND AND" or extra duplicated terms
    self.assertNotIn("AND AND", result.query)
    self.assertEqual(result.query.count("taxonomy_id:9606"), 1)


if __name__ == "__main__":
  unittest.main()
