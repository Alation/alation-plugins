"""Check the public Console listing and retained version 1.x downloads."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.build_plugin import ROOT

REPOSITORY_ROOT = ROOT.parents[1]


class LegacyCompatibilityTests(unittest.TestCase):
    def test_public_marketplaces_list_only_version_two_and_keep_legacy_source(
        self,
    ) -> None:
        for name in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            manifest = json.loads((REPOSITORY_ROOT / name).read_text())
            self.assertEqual(manifest["name"], "alation")
            self.assertTrue(manifest["version"].startswith("1."))
        claude = json.loads(
            (REPOSITORY_ROOT / ".claude-plugin/marketplace.json").read_text()
        )
        codex = json.loads(
            (REPOSITORY_ROOT / ".agents/plugins/marketplace.json").read_text()
        )
        self.assertEqual(len(claude["plugins"]), 1)
        self.assertEqual(len(codex["plugins"]), 1)
        for catalog in (claude, codex):
            self.assertEqual(catalog["plugins"][0]["name"], "alation")
            self.assertEqual(catalog["name"], "alation-plugins")
        self.assertEqual(claude["plugins"][0]["source"], "./plugins/alation")
        self.assertEqual(codex["plugins"][0]["source"]["path"], "./plugins/alation")
        self.assertEqual(claude["plugins"][0]["version"], "2.0.0")
        for manifest_path in (
            "plugin.json",
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
        ):
            manifest = json.loads((ROOT / manifest_path).read_text())
            self.assertEqual(manifest["name"], "alation")
            self.assertEqual(manifest["version"], "2.0.0")
        readme = (REPOSITORY_ROOT / "README.md").read_text()
        self.assertIn("releases/download/v1.1.0-23c1b1f/alation.zip", readme)
        self.assertTrue((REPOSITORY_ROOT / "cli/__main__.py").is_file())
        self.assertTrue((REPOSITORY_ROOT / "skills/setup/SKILL.md").is_file())
        self.assertTrue((REPOSITORY_ROOT / "hooks/session-start").is_file())

    def test_version_two_release_cannot_replace_legacy_latest_channel(self) -> None:
        legacy = (REPOSITORY_ROOT / ".github/workflows/release.yml").read_text()
        console = (REPOSITORY_ROOT / ".github/workflows/console-plugin.yml").read_text()
        self.assertIn("--latest \\", legacy)
        self.assertIn("--latest=false", console)
        self.assertIn("plugins/alation/dist/alation.zip", console)

    def test_legacy_installer_can_still_install_from_latest_release_asset(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary).resolve()
            archive_path = folder / "agent-skills.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("setup/SKILL.md", "# Legacy setup\n")
                archive.writestr("setup/scripts/run-cli", "#!/bin/sh\nexit 0\n")
                archive.writestr(
                    "setup/scripts/cli/__main__.py", "# Bundled legacy CLI\n"
                )
            mock_directory = folder / "mock-bin"
            mock_directory.mkdir()
            curl = mock_directory / "curl"
            curl.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, shutil, sys\n"
                "args = sys.argv[1:]\n"
                "if '-o' in args:\n"
                "    shutil.copyfile(os.environ['ALATION_TEST_SKILLS_ARCHIVE'], args[args.index('-o') + 1])\n"
                "elif args[-1].endswith('/releases/latest'):\n"
                "    print(json.dumps({'assets': [{'name': 'agent-skills.zip', 'browser_download_url': 'https://example.com/agent-skills.zip'}]}))\n"
                "else:\n"
                "    raise SystemExit('Unexpected installer network request')\n"
            )
            curl.chmod(0o755)
            environment = dict(os.environ)
            environment["PATH"] = f"{mock_directory}{os.pathsep}{environment['PATH']}"
            environment["ALATION_TEST_SKILLS_ARCHIVE"] = str(archive_path)
            result = subprocess.run(
                [
                    "bash",
                    str(REPOSITORY_ROOT / "bin/install-agent-skills.sh"),
                    "--scope",
                    "workspace",
                    "--quiet",
                ],
                check=False,
                cwd=folder,
                env=environment,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            installed = folder / ".agents/skills/setup"
            self.assertEqual((installed / "SKILL.md").read_text(), "# Legacy setup\n")
            self.assertTrue((installed / "scripts/cli/__main__.py").is_file())
            self.assertTrue(os.access(installed / "scripts/run-cli", os.X_OK))


if __name__ == "__main__":
    unittest.main()
