import importlib
import json
import pathlib
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
REQUIRED_ADAPTERS = {"codex", "claude-code", "cursor", "dify", "langgraph"}


class ReleaseCheckTest(unittest.TestCase):
  def test_release_check_reports_no_failures(self):
    release_check = importlib.import_module("tools.release_check")
    report = release_check.run_checks(REPO_ROOT)

    self.assertEqual(report["status"], "ok", report)
    self.assertFalse(report["failures"], report["failures"])

  def test_adapters_have_machine_readable_metadata(self):
    for adapter in REQUIRED_ADAPTERS:
      adapter_dir = REPO_ROOT / "adapters" / adapter
      self.assertTrue(adapter_dir.is_dir(), adapter)
      self.assertTrue((adapter_dir / "README.md").is_file(), adapter)
      metadata = json.loads((adapter_dir / "adapter.json").read_text(encoding="utf-8"))
      self.assertEqual(metadata["adapter_id"], adapter)
      self.assertFalse(metadata["copies_business_logic"])

  def test_science_doctor_reports_manifest_status(self):
    from tools import science_doctor

    report = science_doctor.run_checks(root_dir=REPO_ROOT, network=False)
    license_check = report["checks"]["license"]
    manifest = json.loads((REPO_ROOT / "config/package_manifest.json").read_text(encoding="utf-8"))

    self.assertEqual(license_check["status"], "ok")
    self.assertEqual(license_check["edition"], manifest["current_edition"])
    self.assertEqual(license_check["license"], "Apache-2.0")
    self.assertEqual(set(license_check["adapters"]), REQUIRED_ADAPTERS)


if __name__ == "__main__":
  unittest.main()
