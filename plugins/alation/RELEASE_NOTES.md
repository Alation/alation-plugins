## Alation Plugin 2.0

Bring Alation Console into your AI assistant with one skill and an assistant
MCP connection. Search and curate the catalog, work with data products, create
agents and workflows, and get Alation help. This opt-in package uses one skill in place of the bundled CLI and
task-specific skills. Version 1.x remains available through the existing source,
marketplace, installer, and latest-release channel.

### Configure Before Installing

Both downloads are unconfigured templates. An administrator must supply the
Alation tenant URL and manually registered OAuth client ID before distribution.
Administrators can generate a configured marketplace with `--marketplace-output`
and publish it through their organization's plugin management controls. Users
install Alation from that marketplace and sign in individually.

- `alation.zip`: Agent Plugins root manifest, OpenAI OAuth extension, and Claude
  and Codex compatibility files.
- `alation-compatibility.zip`: compatibility manifests for clients that do not
  support the portable OAuth extension.

See [setup instructions](https://github.com/Alation/alation-plugins/blob/main/plugins/alation/docs/setup.md)
and [migration from 1.x](https://github.com/Alation/alation-plugins/blob/main/plugins/alation/MIGRATION.md).

Keep a pinned 1.x release if you need its existing CLI workflows. Version 2
retains the plugin name `alation`, so updating replaces its behavior.
