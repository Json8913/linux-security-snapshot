"""Offline process tests; they never alter system configuration."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/security_snapshot.sh"


class SnapshotTests(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True)

    def test_help(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--output", result.stdout)

    def test_rejects_missing_and_relative_output(self):
        self.assertEqual(self.run_script().returncode, 2)
        self.assertEqual(self.run_script("--output", "relative").returncode, 2)

    def test_rejects_unknown_option(self):
        self.assertEqual(self.run_script("--wipe").returncode, 2)

    def test_rejects_symlink_directory(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "target"
            target.mkdir()
            link = Path(root) / "link"
            link.symlink_to(target, target_is_directory=True)
            self.assertEqual(self.run_script("--output", str(link)).returncode, 2)

    def test_snapshot_writes_private_files(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "evidence"
            result = self.run_script("--output", str(out), "--redact")
            self.assertEqual(result.returncode, 0, result.stderr)
            folders = list(out.glob("snapshot-*"))
            self.assertEqual(len(folders), 1)
            folder = folders[0]
            self.assertTrue((folder / "metadata.txt").exists())
            self.assertTrue((folder / "listeners.txt").exists())
            self.assertTrue((folder / "README_PRIVATE.txt").exists())
            self.assertEqual(folder.stat().st_mode & 0o077, 0)
            self.assertEqual((folder / "metadata.txt").stat().st_mode & 0o077, 0)


if __name__ == "__main__":
    unittest.main()
