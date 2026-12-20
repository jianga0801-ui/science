import importlib
import logging
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error


class NetworkProfileTest(unittest.TestCase):
  def setUp(self):
    self._env = mock.patch.dict(os.environ, {}, clear=True)
    self._env.start()

  def tearDown(self):
    self._env.stop()

  def _load_http_client(self):
    module_name = "skills.science_skills_common.http_client"
    if module_name in sys.modules:
      return importlib.reload(sys.modules[module_name])
    return importlib.import_module(module_name)

  def test_root_config_profiles_match_package_resources(self):
    root_dir = pathlib.Path("config/network_profiles")
    package_dir = pathlib.Path("skills/science_skills_common/network_profiles")

    for root_profile in sorted(root_dir.glob("*.json")):
      # 跳过 base.json 和 *.overlay.json，它们是构建时中间产物
      if root_profile.stem == "base" or root_profile.stem.endswith(".overlay"):
        continue
      package_profile = package_dir / root_profile.name
      with self.subTest(profile=root_profile.name):
        self.assertTrue(package_profile.exists())
        self.assertEqual(
            json.loads(root_profile.read_text(encoding="utf-8")),
            json.loads(package_profile.read_text(encoding="utf-8")),
        )

  def test_builtin_china_profile_keeps_api_urls_official_and_mirrors_downloads(self):
    http_client = self._load_http_client()

    api_client = http_client.HttpClient("https://data.rcsb.org/", qps=10)
    download_client = http_client.HttpClient("https://files.rcsb.org/", qps=10)

    self.assertEqual(
        api_client._resolve_url("rest/v1/core/entry/1CBS"),
        "https://data.rcsb.org/rest/v1/core/entry/1CBS",
    )
    self.assertEqual(
        download_client._resolve_url("download/1CBS.cif"),
        "https://data.pdbj.org/pub/pdb/data/structures/divided/mmCIF/cb/1cbs.cif",
    )

  def test_builtin_default_profile_loads_china_from_package_resources(self):
    http_client = self._load_http_client()
    http_client.DEFAULT_NETWORK_PROFILE_DIR = pathlib.Path(
        "does-not-exist-for-package-resource-test"
    )

    profile = http_client.load_network_profile()

    self.assertEqual(profile["profile"], "china")

  def test_technical_users_can_override_builtin_default_profile(self):
    os.environ["SCIENCE_NETWORK_PROFILE"] = "base"
    http_client = self._load_http_client()

    profile = http_client.load_network_profile()

    self.assertEqual(profile["profile"], "base")

  def test_network_profile_load_is_cached_per_profile_source(self):
    with tempfile.TemporaryDirectory() as temp_dir:
      profile_path = pathlib.Path(temp_dir) / "china.json"
      profile_path.write_text(
          json.dumps({"profile": "china", "sources": {}}),
          encoding="utf-8",
      )
      os.environ["SCIENCE_NETWORK_PROFILE_DIR"] = temp_dir
      os.environ["SCIENCE_NETWORK_PROFILE"] = "china"
      http_client = self._load_http_client()

      with mock.patch.object(
          http_client,
          "_load_network_profile_file",
          wraps=http_client._load_network_profile_file,
      ) as load_profile:
        self.assertEqual(http_client.load_network_profile()["profile"], "china")
        self.assertEqual(http_client.load_network_profile()["profile"], "china")

      load_profile.assert_called_once()

  def test_china_profile_uses_configured_pdb_download_mirror_only(self):
    os.environ["SCIENCE_NETWORK_PROFILE"] = "china"
    http_client = self._load_http_client()

    download_client = http_client.HttpClient("https://files.rcsb.org/", qps=10)
    api_client = http_client.HttpClient("https://data.rcsb.org/", qps=10)

    self.assertEqual(
        download_client._resolve_url("download/1CBS.cif"),
        "https://data.pdbj.org/pub/pdb/data/structures/divided/mmCIF/cb/1cbs.cif",
    )
    self.assertEqual(
        download_client._resolve_url("download/1CBS.pdb"),
        "https://data.pdbj.org/pub/pdb/data/structures/divided/pdb/cb/pdb1cbs.ent",
    )
    self.assertEqual(
        api_client._resolve_url("rest/v1/core/entry/1CBS"),
        "https://data.rcsb.org/rest/v1/core/entry/1CBS",
    )

  def test_china_profile_covers_real_files_beta_pdb_download_paths(self):
    os.environ["SCIENCE_NETWORK_PROFILE"] = "china"
    http_client = self._load_http_client()

    client = http_client.HttpClient("https://files-beta.rcsb.org", qps=10)

    self.assertEqual(
        client._resolve_url(
            "/pub/wwpdb/pdb/data/entries/cb/pdb_00001cbs/"
            "structures/pdb_00001cbs.cif.gz"
        ),
        "https://data.pdbj.org/pub/pdb/data/structures/divided/mmCIF/cb/1cbs.cif.gz",
    )
    self.assertEqual(
        client._resolve_url(
            "/pub/wwpdb/pdb/data/entries/cb/pdb_00001cbs/"
            "structures/pdb_00001cbs.pdb.gz"
        ),
        "https://data.pdbj.org/pub/pdb/data/structures/divided/pdb/cb/pdb1cbs.ent.gz",
    )

  def test_missing_profile_reports_chinese_diagnostic(self):
    with tempfile.TemporaryDirectory() as temp_dir:
      os.environ["SCIENCE_NETWORK_PROFILE_DIR"] = temp_dir
      os.environ["SCIENCE_NETWORK_PROFILE"] = "missing"
      http_client = self._load_http_client()

      with self.assertRaisesRegex(http_client.NetworkProfileError, "网络 profile"):
        http_client.load_network_profile()

  def test_http_error_redacts_sensitive_query_params(self):
    http_client = self._load_http_client()
    client = http_client.HttpClient("https://example.test/", qps=100, max_retries=0)

    def fake_urlopen(request, timeout):
      raise urllib.error.HTTPError(
          request.full_url,
          403,
          "Forbidden",
          {},
          None,
      )

    with mock.patch.object(http_client.urllib.request, "urlopen", fake_urlopen):
      with self.assertRaises(http_client.HttpError) as ctx:
        client.fetch_json("endpoint?api_key=SECRET123&term=cancer")

    message = str(ctx.exception)
    self.assertNotIn("SECRET123", message)
    self.assertNotIn("api_key=SECRET123", message)
    self.assertIn("api_key=REDACTED", message)

  def test_http_client_uses_https_proxy_env_when_science_proxy_is_unset(self):
    os.environ["HTTPS_PROXY"] = "http://proxy.example:7890"
    http_client = self._load_http_client()

    class Headers(dict):
      def get_content_charset(self):
        return "utf-8"

    class Response:
      status = 200
      headers = Headers()
      url = "https://example.test/endpoint"

      def read(self):
        return b"{}"

      def close(self):
        pass

    class Opener:
      def open(self, request, timeout):
        return Response()

    with (
        mock.patch.object(
            http_client.urllib.request,
            "build_opener",
            return_value=Opener(),
        ) as build_opener,
        mock.patch.object(http_client.urllib.request, "urlopen") as urlopen,
    ):
      client = http_client.HttpClient("https://example.test/", qps=100, max_retries=0)
      self.assertEqual(client.fetch_json("endpoint"), {})

    build_opener.assert_called_once()
    urlopen.assert_not_called()

  def test_file_lock_fallback_logs_warning_when_no_platform_lock_exists(self):
    http_client = self._load_http_client()
    http_client.fcntl = None
    http_client.msvcrt = None

    with tempfile.TemporaryFile("w+") as f:
      with self.assertLogs(level=logging.WARNING) as logs:
        with http_client._exclusive_file_lock(f):
          pass

    self.assertTrue(
        any("without cross-process locking" in message for message in logs.output),
        logs.output,
    )


if __name__ == "__main__":
  unittest.main()
