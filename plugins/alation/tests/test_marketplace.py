"""Check that both public catalogs resolve to the current Console plugin."""

from __future__ import annotations

import json
import unittest

from tools.build_plugin import ROOT, VERSION

REPOSITORY_ROOT = ROOT.parents[1]


class MarketplaceTests(unittest.TestCase):
    def test_public_marketplaces_resolve_to_the_same_current_plugin(self) -> None:
        for name in (
            ".claude-plugin/marketplace.json",
            ".agents/plugins/marketplace.json",
        ):
            with self.subTest(catalog=name):
                catalog = json.loads((REPOSITORY_ROOT / name).read_text())
                self.assertEqual(catalog["name"], "alation-plugins")
                self.assertEqual(len(catalog["plugins"]), 1)
                entry = catalog["plugins"][0]
                self.assertEqual(entry["name"], "alation")
                source = entry["source"]
                path = source if isinstance(source, str) else source["path"]
                plugin = (REPOSITORY_ROOT / path).resolve()
                self.assertEqual(plugin, ROOT)
                for manifest_path in (
                    "plugin.json",
                    ".claude-plugin/plugin.json",
                    ".codex-plugin/plugin.json",
                ):
                    manifest = json.loads((plugin / manifest_path).read_text())
                    self.assertEqual(manifest["name"], entry["name"])
                    self.assertEqual(manifest["version"], VERSION)
                if "version" in entry:
                    self.assertEqual(entry["version"], VERSION)


if __name__ == "__main__":
    unittest.main()
