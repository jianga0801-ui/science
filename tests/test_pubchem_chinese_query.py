import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PUBCHEM_SCRIPTS = ROOT / "skills" / "pubchem_database" / "scripts"


def _load_script_module(module_name: str):
  path = PUBCHEM_SCRIPTS / f"{module_name}.py"
  spec = importlib.util.spec_from_file_location(module_name, path)
  module = importlib.util.module_from_spec(spec)
  sys.modules[module_name] = module
  spec.loader.exec_module(module)
  return module


class PubChemChineseQueryTest(unittest.TestCase):

  def setUp(self):
    self._original_modules = dict(sys.modules)

  def tearDown(self):
    # Restore sys.modules to prevent pollution across test methods
    for key in list(sys.modules.keys()):
      if key not in self._original_modules:
        del sys.modules[key]
      else:
        sys.modules[key] = self._original_modules[key]

  def test_translates_known_drugs(self):
    normalizer = _load_script_module("pubchem_query_normalizer")
    res = normalizer.normalize_pubchem_query("阿司匹林")
    self.assertTrue(res.changed)
    self.assertEqual(res.language, "zh")
    self.assertEqual(res.query, "Aspirin")

  def test_single_character_shui_boundary_protection(self):
    normalizer = _load_script_module("pubchem_query_normalizer")
    
    # Standalone "水"
    res1 = normalizer.normalize_pubchem_query("水")
    self.assertTrue(res1.changed)
    self.assertEqual(res1.query, "Water")

    # Conjunction "乙醇和水"
    res2 = normalizer.normalize_pubchem_query("乙醇和水")
    self.assertTrue(res2.changed)
    self.assertEqual("Ethanol", res2.query)

    # False positive "疏水"
    res3 = normalizer.normalize_pubchem_query("疏水氨基酸")
    self.assertTrue(res3.changed)
    self.assertNotIn("Water", res3.query)

    # False positive "亲水"
    res4 = normalizer.normalize_pubchem_query("亲水物")
    self.assertTrue(res4.changed)
    self.assertNotIn("Water", res4.query)

  def test_no_chinese_early_exit(self):
    normalizer = _load_script_module("pubchem_query_normalizer")
    res = normalizer.normalize_pubchem_query("aspirin")
    self.assertFalse(res.changed)
    self.assertEqual(res.language, "en")
    self.assertEqual(res.query, "aspirin")

  def test_resolve_intercepts_and_normalizes_chinese(self):
    pubchem_api = _load_script_module("pubchem_api")
    captured_urls = []

    def fake_make_request(url):
      captured_urls.append(url)
      return {"cids": [2244]}

    with mock.patch.object(pubchem_api, "make_request", fake_make_request):
      # Try resolving Chinese drug name "青霉素"
      pubchem_api.resolve(name="青霉素")

    self.assertTrue(len(captured_urls) > 0)
    import urllib.parse
    decoded_url = urllib.parse.unquote(captured_urls[0])
    self.assertIn("Penicillin", decoded_url)
    self.assertNotIn("青霉素", decoded_url)

  def test_empty_or_whitespace_input(self):
    normalizer = _load_script_module("pubchem_query_normalizer")
    res1 = normalizer.normalize_pubchem_query("")
    self.assertFalse(res1.changed)
    self.assertEqual(res1.query, "")

    res2 = normalizer.normalize_pubchem_query("   ")
    self.assertFalse(res2.changed)
    self.assertEqual(res2.query, "")


if __name__ == "__main__":
  unittest.main()
