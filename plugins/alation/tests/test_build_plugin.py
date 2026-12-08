"""Offline checks for package integrity and tenant configuration."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.build_plugin import (
    FILES,
    ROOT,
    VERSION,
    ZIP_TIMESTAMP,
    build,
    build_marketplace,
    tenant_origin,
)


class PluginBuildTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        for name in FILES:
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def package(self, name: str = "plugin.zip", **kwargs: object) -> Path:
        path = self.root / name
        build(self.source, path, **kwargs)
        return path

    def test_repository_connection_files_are_unconfigured_templates(self) -> None:
        for name in ("mcp.json", ".mcp.json", ".mcp.codex.json"):
            server = json.loads((ROOT / name).read_bytes())["mcpServers"][
                "alation-assistant"
            ]
            self.assertEqual(
                server["url"], "https://tenant.example.com/ai/mcp/assistant/"
            )
            if name == "mcp.json":
                client = server["extensions"]["com.openai"]["auth"]["client"]
                self.assertEqual(
                    client,
                    {
                        "mode": "provided",
                        "clientId": "REPLACE_WITH_REGISTERED_CLIENT_ID",
                    },
                )
            else:
                self.assertEqual(
                    server["oauth"]["clientId"], "REPLACE_WITH_REGISTERED_CLIENT_ID"
                )

    def test_template_is_reproducible_and_contains_only_named_files(self) -> None:
        (self.source / "credentials.local").write_text("DO_NOT_PACKAGE")
        first, second = self.package(), self.package("second.zip")
        self.assertEqual(first.read_bytes(), second.read_bytes())
        with zipfile.ZipFile(first) as archive:
            self.assertEqual(archive.namelist(), sorted(FILES))
            self.assertIsNone(archive.testzip())
            for member in archive.infolist():
                self.assertEqual(member.date_time, ZIP_TIMESTAMP)
                self.assertEqual(member.external_attr >> 16, 0o100644)
                self.assertNotIn(b"DO_NOT_PACKAGE", archive.read(member.filename))
            config = json.loads(archive.read("mcp.json"))
            server = config["mcpServers"]["alation-assistant"]
            self.assertEqual(
                server["url"], "https://tenant.example.com/ai/mcp/assistant/"
            )
            self.assertEqual(
                server["extensions"]["com.openai"]["auth"]["client"],
                {"mode": "provided", "clientId": "REPLACE_WITH_REGISTERED_CLIENT_ID"},
            )
        self.assertEqual(
            first.with_suffix(".zip.sha256").read_text(),
            f"{hashlib.sha256(first.read_bytes()).hexdigest()}  plugin.zip\n",
        )

    def test_tenant_settings_do_not_mutate_sources_or_include_secrets(self) -> None:
        original = (self.source / "mcp.json").read_bytes()
        path = self.package(
            tenant_url="https://catalog.example.com",
            registered_client_id="example-claude-client",
            codex_client_id="example-codex-client",
            token_auth_method="client_secret_basic",
        )
        with zipfile.ZipFile(path) as archive:
            portable = json.loads(archive.read("mcp.json"))["mcpServers"][
                "alation-assistant"
            ]
            auth = portable["extensions"]["com.openai"]["auth"]
            self.assertEqual(
                portable["url"], "https://catalog.example.com/ai/mcp/assistant/"
            )
            self.assertEqual(auth["client"]["clientId"], "example-codex-client")
            self.assertEqual(
                auth["client"]["tokenEndpointAuthMethod"], "client_secret_basic"
            )
            self.assertNotIn("clientSecret", auth["client"])
            for name, identifier, port in (
                (".mcp.json", "example-claude-client", 8765),
                (".mcp.codex.json", "example-codex-client", 8766),
            ):
                server = json.loads(archive.read(name))["mcpServers"][
                    "alation-assistant"
                ]
                self.assertEqual(
                    server["oauth"], {"clientId": identifier, "callbackPort": port}
                )
            self.assertIn(b"https://catalog.example.com", archive.read("CONNECTION.md"))
        self.assertEqual((self.source / "mcp.json").read_bytes(), original)

    def test_compatibility_build_keeps_adapters_and_shared_skill(self) -> None:
        with zipfile.ZipFile(self.package(package_format="compatibility")) as archive:
            self.assertEqual(
                set(archive.namelist()), FILES - {"plugin.json", "mcp.json"}
            )
            for name in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
                self.assertEqual(json.loads(archive.read(name))["version"], VERSION)
            self.assertEqual(
                archive.read("skills/alation-assistant/SKILL.md"),
                (ROOT / "skills/alation-assistant/SKILL.md").read_bytes(),
            )

    def test_configured_marketplace_resolves_both_clients_to_the_same_plugin(
        self,
    ) -> None:
        output = self.root / "marketplace"
        with self.assertRaises(ValueError):
            build_marketplace(self.source, output)
        build_marketplace(
            self.source,
            output,
            tenant_url="https://catalog.example.com",
            registered_client_id="example-client",
        )
        for name in (
            ".claude-plugin/marketplace.json",
            ".agents/plugins/marketplace.json",
        ):
            catalog = json.loads((output / name).read_bytes())
            self.assertEqual(catalog["name"], "alation-console")
            entry = catalog["plugins"][0]
            self.assertEqual(entry["name"], "alation")
            source = entry["source"]
            relative = source if isinstance(source, str) else source["path"]
            plugin = output / relative
            self.assertEqual(
                json.loads((plugin / "plugin.json").read_bytes())["version"], VERSION
            )
            server = json.loads((plugin / "mcp.json").read_bytes())["mcpServers"][
                "alation-assistant"
            ]
            self.assertEqual(
                server["url"], "https://catalog.example.com/ai/mcp/assistant/"
            )
            self.assertEqual(
                {
                    str(path.relative_to(plugin))
                    for path in plugin.rglob("*")
                    if path.is_file()
                },
                FILES,
            )
        with self.assertRaises(ValueError):
            build_marketplace(self.source, output)
        self.assertIn(b"tenant.example.com", (self.source / "mcp.json").read_bytes())

    def test_identity_and_asset_path_changes_are_rejected(self) -> None:
        for field, value in (("version", "9.9.9"), ("name", "another-plugin")):
            with self.subTest(field=field):
                path = self.source / "plugin.json"
                original = path.read_bytes()
                manifest = json.loads(original)
                manifest[field] = value
                path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError):
                    self.package()
                path.write_bytes(original)
        root = self.source / "plugin.json"
        codex = self.source / ".codex-plugin/plugin.json"
        for path in (root, codex):
            manifest = json.loads(path.read_bytes())
            interface = (
                manifest["interface"]
                if path == codex
                else manifest["extensions"]["com.openai"]["interface"]
            )
            interface["logo"] = "./../outside.png"
            path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            self.package()

    def test_missing_assets_symlinks_and_existing_output_are_rejected(self) -> None:
        icon = self.source / "assets/icon.png"
        saved = icon.read_bytes()
        icon.unlink()
        with self.assertRaises(OSError):
            self.package()
        external = self.root / "external.png"
        external.write_bytes(saved)
        icon.symlink_to(external)
        with self.assertRaises(ValueError):
            self.package()
        icon.unlink()
        icon.write_bytes(saved)
        result = self.package()
        original = result.read_bytes()
        with self.assertRaises(ValueError):
            self.package()
        self.assertEqual(result.read_bytes(), original)

    def test_invalid_configuration_is_rejected(self) -> None:
        for kwargs in (
            {"tenant_url": "https://catalog.example.com"},
            {"registered_client_id": "example-client"},
            {"codex_client_id": "example-client"},
            {"registered_client_id": "", "tenant_url": "https://catalog.example.com"},
            {"claude_port": True},
            {"codex_port": 70000},
            {"package_format": "unknown"},
            {"token_auth_method": "unknown"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.package(**kwargs)

    def test_non_origin_and_credential_urls_are_rejected(self) -> None:
        for value in (
            "http://catalog.example.com",
            "https://user@catalog.example.com",
            "https://catalog.example.com/path",
            "https://catalog.example.com?key=value",
            "https://catalog.example.com#fragment",
            "https://127.0.0.1",
            "https://service.local",
            "https://catalog.example.com:8443",
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                tenant_origin(value)
        self.assertEqual(
            tenant_origin("https://CATALOG.EXAMPLE.COM:443/"),
            "https://catalog.example.com",
        )


if __name__ == "__main__":
    unittest.main()
