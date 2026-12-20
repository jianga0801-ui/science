import os
import pathlib
import subprocess
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


class ScriptEntrypointTest(unittest.TestCase):
  def test_http_client_scripts_show_help_without_installed_package(self):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)

    scripts = sorted(
        script.relative_to(REPO_ROOT)
        for script in (REPO_ROOT / "skills").glob("*/scripts/*.py")
        if "http_client" in script.read_text(encoding="utf-8")
    )
    for script in scripts:
      with self.subTest(script=script):
        result = subprocess.run(
            [sys.executable, str(script), "--help"],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        output = (result.stdout + result.stderr).lower()

        self.assertNotIn("modulenotfounderror", output)
        self.assertTrue(
            result.returncode == 0 or "usage:" in output or "available:" in output,
            result.stderr,
        )


if __name__ == "__main__":
  unittest.main()
