"""Offline process tests; they never alter system configuration."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/security_snapshot.sh"


class SnapshotTests(unittest.TestCase):
    def run_script(self, *args, env=None):
        return subprocess.run(["bash", str(SCRIPT), *args],
                              capture_output=True, text=True, env=env)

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
            self.assertTrue((folder / "summary.tsv").exists())
            self.assertEqual((folder / "summary.tsv").stat().st_mode & 0o077, 0)
            self.assertEqual(folder.stat().st_mode & 0o077, 0)
            self.assertEqual((folder / "metadata.txt").stat().st_mode & 0o077, 0)


    def test_summary_distinguishes_collected_nonzero_and_missing_commands(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            for command in ("bash", "uname", "mkdir", "date", "mktemp",
                            "grep", "sed", "mv", "rm"):
                path = shutil.which(command)
                self.assertIsNotNone(path, command)
                (bin_dir / command).symlink_to(path)
            for command, status in (("ss", 0), ("ufw", 7), ("systemctl", 3)):
                stub = bin_dir / command
                stub.write_text(f"#!/bin/bash\necho stub\nexit {status}\n")
                stub.chmod(0o700)
            env = dict(os.environ, PATH=str(bin_dir))
            out = root / "evidence"
            result = self.run_script("--output", str(out), "--redact", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            folder = next(out.glob("snapshot-*"))
            summary = (folder / "summary.tsv").read_text()
            self.assertIn("listeners\tCOLLECTED\t0", summary)
            self.assertIn("firewall\tNONZERO\t7", summary)
            self.assertIn("updates\tUNAVAILABLE\t-", summary)
            self.assertIn("sshd_status\tNONZERO\t3", summary)
            self.assertIn("[UNAVAILABLE: apt]", (folder / "updates.txt").read_text())
            self.assertIn("[COMMAND RETURNED NONZERO: 7]",
                          (folder / "firewall.txt").read_text())


if __name__ == "__main__":
    unittest.main()
