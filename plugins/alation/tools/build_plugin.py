#!/usr/bin/env python3
"""Build a template or tenant-configured Alation plugin without installing it."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import re
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.0.0"
EXAMPLE_TENANT = "https://tenant.example.com"
EXAMPLE_CLIENT_ID = "REPLACE_WITH_REGISTERED_CLIENT_ID"
ASSISTANT_PATH = "/ai/mcp/assistant/"
ASSETS = (
    "assets/alation-favicon-black.svg",
    "assets/alation-favicon-white.svg",
    "assets/alation-logo-primary-black.svg",
    "assets/alation-logo-primary-white.svg",
    "assets/alation-logo-secondary-black.svg",
    "assets/alation-logo-secondary-white.svg",
    "assets/icon.png",
    "assets/icon-dark.png",
)
FILES = frozenset(
    (
        "plugin.json",
        "mcp.json",
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".mcp.json",
        ".mcp.codex.json",
        "skills/alation-assistant/SKILL.md",
        "README.md",
        "CONNECTION.md",
        "MIGRATION.md",
        "LICENSE",
        "docs/setup.md",
        "assets/README.md",
        *ASSETS,
    )
)
TOKEN_AUTH_METHODS = ("none", "client_secret_basic", "client_secret_post")
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def tenant_origin(value: str) -> str:
    """Accept an HTTPS DNS origin without credentials or URL parameters."""
    if value != value.strip() or any(char.isspace() for char in value):
        raise ValueError("Tenant URL must not contain whitespace.")
    parsed = urlsplit(value)
    host = parsed.hostname or ""
    if (
        parsed.scheme != "https"
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in (None, 443)
        or parsed.path not in ("", "/")
        or "?" in value
        or "#" in value
        or parsed.netloc.lower() not in (host, f"{host}:443")
        or len(host) > 253
        or "." not in host
        or host.endswith((".localhost", ".local"))
        or any(
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in host.split(".")
        )
    ):
        raise ValueError(
            "Use an HTTPS tenant DNS origin without a path or credentials."
        )
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return f"https://{host}"
    raise ValueError("Use the tenant DNS hostname, not an IP address.")


def client_id(value: str) -> str:
    """Accept a public registration identifier, never a secret argument."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:@+-]{0,199}", value):
        raise ValueError("Client ID must be 1–200 ASCII identifier characters.")
    return value


def callback_port(value: int) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not 1024 <= value <= 65535
    ):
        raise ValueError("Callback port must be an integer from 1024 to 65535.")
    return value


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def read_file(root: Path, name: str) -> bytes:
    path = root / name
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError(f"Plugin source paths must not contain symlinks: {name}")
    return path.read_bytes()


def validate_manifests(payload: dict[str, bytes]) -> None:
    manifests = [
        json.loads(payload[name])
        for name in (
            "plugin.json",
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
        )
    ]
    root, claude, codex = manifests
    if any(
        item.get("name") != "alation" or item.get("version") != VERSION
        for item in manifests
    ):
        raise ValueError(
            "All plugin identities must be alation with the release version."
        )
    if (
        root.get("$schema")
        != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    ):
        raise ValueError("Root plugin manifest must declare the Agent Plugins schema.")
    if set(root) - {
        "$schema",
        "name",
        "version",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "extensions",
    }:
        raise ValueError("Unexpected portable manifest fields.")
    interface = root["extensions"]["com.openai"]["interface"]
    if interface != codex["interface"]:
        raise ValueError("Portable and compatibility presentation must agree.")
    if (
        codex.get("mcpServers") != "./.mcp.codex.json"
        or codex.get("skills") != "./skills/"
    ):
        raise ValueError(
            "Codex compatibility component paths differ from the contract."
        )
    for key, value in claude.items():
        if root.get(key) != value or codex.get(key) != value:
            raise ValueError("Manifest identity metadata must agree.")
    if not 1 <= len(interface["shortDescription"]) <= 30:
        raise ValueError("Listing short description must contain 1–30 characters.")
    prompts = interface["defaultPrompt"]
    if (
        not isinstance(prompts, list)
        or not 1 <= len(prompts) <= 3
        or any(
            not isinstance(item, str)
            or not item.strip()
            or len(item) > 128
            or "\n" in item
            or "\r" in item
            for item in prompts
        )
        or len(set(prompts)) != len(prompts)
    ):
        raise ValueError("Use up to three distinct, single-line starter prompts.")
    for field in ("logo", "logoDark", "composerIcon"):
        value = interface[field]
        if value not in {f"./{name}" for name in ASSETS} or value[2:] not in payload:
            raise ValueError("Listing assets must reference packaged brand files.")


def build(
    root: Path,
    output: Path,
    *,
    tenant_url: str | None = None,
    registered_client_id: str | None = None,
    codex_client_id: str | None = None,
    claude_port: int = 8765,
    codex_port: int = 8766,
    token_auth_method: str | None = None,
    package_format: str = "portable",
) -> str:
    """Write only the reviewed file set, leaving source configuration unchanged."""
    if (tenant_url is None) != (registered_client_id is None):
        raise ValueError("Supply --tenant-url and --client-id together.")
    if codex_client_id is not None and registered_client_id is None:
        raise ValueError("--codex-client-id requires a tenant and shared client ID.")
    if package_format not in ("portable", "compatibility"):
        raise ValueError("Choose portable or compatibility format.")
    if token_auth_method is not None and token_auth_method not in TOKEN_AUTH_METHODS:
        raise ValueError("Unsupported token authentication method.")
    origin = tenant_origin(tenant_url if tenant_url is not None else EXAMPLE_TENANT)
    claude_client = client_id(
        registered_client_id if registered_client_id is not None else EXAMPLE_CLIENT_ID
    )
    codex_client = client_id(
        codex_client_id if codex_client_id is not None else claude_client
    )
    claude_port, codex_port = callback_port(claude_port), callback_port(codex_port)
    checksum = output.with_suffix(output.suffix + ".sha256")
    if (
        output.exists()
        or output.is_symlink()
        or checksum.exists()
        or checksum.is_symlink()
    ):
        raise ValueError("Output already exists. Choose a new output path.")
    payload = {name: read_file(root, name) for name in sorted(FILES)}
    validate_manifests(payload)
    endpoint = f"{origin}{ASSISTANT_PATH}"
    for name, identifier, port in (
        (".mcp.json", claude_client, claude_port),
        (".mcp.codex.json", codex_client, codex_port),
    ):
        payload[name] = json_bytes(
            {
                "mcpServers": {
                    "alation-assistant": {
                        "type": "http",
                        "url": endpoint,
                        "oauth": {"clientId": identifier, "callbackPort": port},
                    }
                }
            }
        )
    client = {"mode": "provided", "clientId": codex_client}
    if token_auth_method is not None:
        client["tokenEndpointAuthMethod"] = token_auth_method
    payload["mcp.json"] = json_bytes(
        {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
            "mcpServers": {
                "alation-assistant": {
                    "type": "streamable-http",
                    "url": endpoint,
                    "extensions": {
                        "com.openai": {"auth": {"type": "oauth", "client": client}}
                    },
                }
            },
        }
    )
    if tenant_url is not None:
        payload["CONNECTION.md"] += (
            "\n## Configured Build\n\n"
            f"- Tenant: `{origin}`\n"
            f"- Assistant endpoint: `{endpoint}`\n"
            f"- Claude client ID: `{claude_client}`\n"
            f"- Codex client ID: `{codex_client}`\n\n"
            "These client IDs are public configuration. Register the exact redirect "
            "used by each host. Supply any required secret only in that host's "
            "secure connection settings.\n"
        ).encode()
    if package_format == "compatibility":
        del payload["plugin.json"], payload["mcp.json"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=output.parent, suffix=".zip", delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(
            temporary_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9
        ) as archive:
            for name, content in sorted(payload.items()):
                member = zipfile.ZipInfo(name, date_time=ZIP_TIMESTAMP)
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                member.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(member, content, compresslevel=9)
        with output.open("xb") as destination:
            destination.write(temporary_path.read_bytes())
    finally:
        temporary_path.unlink(missing_ok=True)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(output.suffix + ".sha256").write_text(
        f"{digest}  {output.name}\n", encoding="ascii"
    )
    return digest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tenant-url")
    parser.add_argument("--client-id")
    parser.add_argument("--codex-client-id")
    parser.add_argument("--claude-callback-port", type=int, default=8765)
    parser.add_argument("--codex-callback-port", type=int, default=8766)
    parser.add_argument("--token-auth-method", choices=TOKEN_AUTH_METHODS)
    parser.add_argument(
        "--format", choices=("portable", "compatibility"), default="portable"
    )
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--output", type=Path)
    destination.add_argument("--marketplace-output", type=Path)
    args = parser.parse_args()
    try:
        options = {
            "tenant_url": args.tenant_url,
            "registered_client_id": args.client_id,
            "codex_client_id": args.codex_client_id,
            "claude_port": args.claude_callback_port,
            "codex_port": args.codex_callback_port,
            "token_auth_method": args.token_auth_method,
            "package_format": args.format,
        }
        if args.marketplace_output is not None:
            build_marketplace(ROOT, args.marketplace_output, **options)
            print(f"Built marketplace at {args.marketplace_output}")
        else:
            output = args.output or ROOT / "dist/alation.zip"
            digest = build(ROOT, output, **options)
            print(f"Built {output} (SHA-256: {digest})")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"Build failed: {exc}\n")
    if args.tenant_url is None:
        print(
            "Template only: configure the tenant URL and client ID before installing."
        )


def build_marketplace(
    root: Path,
    output: Path,
    *,
    tenant_url: str | None = None,
    registered_client_id: str | None = None,
    codex_client_id: str | None = None,
    claude_port: int = 8765,
    codex_port: int = 8766,
    token_auth_method: str | None = None,
    package_format: str = "portable",
) -> None:
    """Create an opt-in catalog without changing the repository's 1.x catalog."""
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists. Choose a new output path.")
    if not tenant_url or not registered_client_id:
        raise ValueError(
            "A marketplace requires a tenant URL and registered client ID."
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        staging = Path(temporary)
        archive_path = staging / "alation.zip"
        build(
            root,
            archive_path,
            tenant_url=tenant_url,
            registered_client_id=registered_client_id,
            codex_client_id=codex_client_id,
            claude_port=claude_port,
            codex_port=codex_port,
            token_auth_method=token_auth_method,
            package_format=package_format,
        )
        catalog_root = staging / "marketplace"
        plugin_root = catalog_root / "plugins/alation"
        with zipfile.ZipFile(archive_path) as archive:
            for name in archive.namelist():
                path = plugin_root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(archive.read(name))
        catalogs = {
            ".claude-plugin/marketplace.json": {
                "name": "alation-console",
                "owner": {"name": "Alation"},
                "description": "Alation Console in your AI assistant",
                "plugins": [{"name": "alation", "source": "./plugins/alation"}],
            },
            ".agents/plugins/marketplace.json": {
                "name": "alation-console",
                "interface": {"displayName": "Alation Console"},
                "plugins": [
                    {
                        "name": "alation",
                        "source": {"source": "local", "path": "./plugins/alation"},
                        "policy": {
                            "installation": "AVAILABLE",
                            "authentication": "ON_INSTALL",
                        },
                        "category": "Productivity",
                    }
                ],
            },
        }
        for name, catalog in catalogs.items():
            path = catalog_root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(json_bytes(catalog))
        catalog_root.rename(output)


if __name__ == "__main__":
    main()
