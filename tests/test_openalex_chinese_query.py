import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
OPENALEX_SCRIPTS = ROOT / "skills" / "literature_search_openalex" / "scripts"

# Mock dotenv module to avoid dependency import error during testing
sys.modules["dotenv"] = mock.MagicMock()


def _load_script_module(module_name: str):
  path = OPENALEX_SCRIPTS / f"{module_name}.py"
  spec = importlib.util.spec_from_file_location(module_name, path)
  module = importlib.util.module_from_spec(spec)
  sys.modules[module_name] = module
  spec.loader.exec_module(module)
  return module


class OpenAlexChineseQueryTest(unittest.TestCase):

  def setUp(self):
    self._original_modules = dict(sys.modules)

  def tearDown(self):
    # Restore sys.modules to prevent pollution across test methods
    for key in list(sys.modules.keys()):
      if key not in self._original_modules:
        del sys.modules[key]
      else:
        sys.modules[key] = self._original_modules[key]

  def test_translates_academic_concepts_and_filters_stop_words(self):
    normalizer = _load_script_module("openalex_query_normalizer")
    # "关于人工智能在药物研发中的应用研究"
    # AI -> artificial intelligence
    # 药物研发 -> drug discovery
    # 应用 -> application
    # 停用词/修饰词/其他 -> 关于, 在, 中的, 研究 -> filtered
    res = normalizer.normalize_openalex_query("关于人工智能在药物研发中的应用研究")
    self.assertTrue(res.changed)
    self.assertEqual(res.language, "zh")
    self.assertIn("artificial intelligence", res.query)
    self.assertIn("drug discovery", res.query)
    self.assertIn("application", res.query)
    self.assertNotIn("关于", res.query)
    self.assertNotIn("研究", res.query)

  def test_mixed_language_and_boolean_exclusion(self):
    normalizer = _load_script_module("openalex_query_normalizer")
    res = normalizer.normalize_openalex_query("深度学习 AND cancer 机制")
    self.assertTrue(res.changed)
    self.assertIn("deep learning", res.query)
    self.assertIn("cancer", res.query)
    self.assertIn("mechanism", res.query)
    self.assertNotIn("AND", res.query)

  def test_no_chinese_early_exit(self):
    normalizer = _load_script_module("openalex_query_normalizer")
    res = normalizer.normalize_openalex_query("CRISPR gene editing")
    self.assertFalse(res.changed)
    self.assertEqual(res.language, "en")
    self.assertEqual(res.query, "CRISPR gene editing")

  def test_handle_resolve_normalizes_query(self):
    openalex_cli = _load_script_module("openalex_cli")
    captured_params = []

    def fake_fetch_with_retry(url, params, **kwargs):
      captured_params.append(params)
      return {"results": []}

    with mock.patch("openalex_cli.fetch_with_retry", fake_fetch_with_retry):
      args = mock.MagicMock()
      args.entity_type = "works"
      args.query = "关于深度学习的论文"
      args.per_page = 5
      args.api_key = None
      
      openalex_cli.handle_resolve(args)

    self.assertTrue(len(captured_params) > 0)
    search_param = captured_params[0]["search"]
    self.assertIn("deep learning", search_param)
    self.assertNotIn("关于", search_param)
    self.assertNotIn("论文", search_param)

  def test_handle_filter_normalizes_search(self):
    openalex_cli = _load_script_module("openalex_cli")
    captured_params = []

    def fake_fetch_with_retry(url, params, **kwargs):
      captured_params.append(params)
      return {"results": []}

    with mock.patch("openalex_cli.fetch_with_retry", fake_fetch_with_retry):
      args = mock.MagicMock()
      args.entity_type = "works"
      args.search = "癌症免疫疗法"
      args.filter = None
      args.sort = None
      args.group_by = None
      args.per_page = 10
      args.page = 1
      args.sample = None
      args.seed = None
      args.select = None
      args.api_key = None
      
      openalex_cli.handle_filter(args)

    self.assertTrue(len(captured_urls := captured_params) > 0)
    search_param = captured_urls[0]["search"]
    self.assertIn("cancer immunotherapy", search_param)


  def test_empty_or_whitespace_input(self):
    normalizer = _load_script_module("openalex_query_normalizer")
    res1 = normalizer.normalize_openalex_query("")
    self.assertFalse(res1.changed)
    self.assertEqual(res1.query, "")

    res2 = normalizer.normalize_openalex_query("   ")
    self.assertFalse(res2.changed)
    self.assertEqual(res2.query, "")

  def test_openalex_mailto_env_is_added_to_api_urls(self):
    openalex_cli = _load_script_module("openalex_cli")

    with mock.patch.dict("os.environ", {"OPENALEX_MAILTO": "user@example.com"}):
      url = openalex_cli._build_url_with_credentials(
          "https://api.openalex.org/works?per_page=1",
          api_key=None,
      )

    self.assertIn("mailto=user%40example.com", url)

  def test_openalex_mailto_and_api_key_are_both_added_without_logging_params(self):
    openalex_cli = _load_script_module("openalex_cli")

    with mock.patch.dict("os.environ", {"OPENALEX_MAILTO": "user@example.com"}):
      url = openalex_cli._build_url_with_credentials(
          "https://api.openalex.org/works?per_page=1",
          api_key="secret-key",
      )

    self.assertIn("mailto=user%40example.com", url)
    self.assertIn("api_key=secret-key", url)


if __name__ == "__main__":
  unittest.main()
