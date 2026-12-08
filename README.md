# Alation Plugin

Use Alation Console in your AI assistant. Search and curate the catalog, work
with data products, create agents and workflows, and get Alation help.

## Install Version 2.0

Add this marketplace to your AI assistant:

```text
https://github.com/Alation/alation-plugins
```

Install **Alation** from **Alation Plugins**. The marketplace contains one
plugin, named `alation`, at version 2.0. Administrators can make this marketplace
available through their organization's plugin controls. No custom marketplace,
source checkout, or package build is required.

For Claude Code, add the marketplace and install the plugin:

```bash
claude plugin marketplace add Alation/alation-plugins
claude plugin install alation@alation-plugins
```

For Codex, add the marketplace, then select it in **Plugins** and install Alation:

```bash
codex plugin marketplace add https://github.com/Alation/alation-plugins.git
```

Your administrator still registers the Alation OAuth client and configures the
tenant connection in your AI assistant. Each user signs in with their own
Alation account. The public plugin contains example connection settings, not
your organization's tenant or credentials.

See the [setup guide](plugins/alation/docs/setup.md) for connection requirements
and [Console capabilities](plugins/alation/README.md#what-you-can-do) for tasks.

## Keep Using Version 1.x

The CLI-based 1.x plugin is available as a pinned release download:

- [Download the 1.1.0 plugin ZIP](https://github.com/Alation/alation-plugins/releases/download/v1.1.0-23c1b1f/alation.zip).
- [Version 1.1.0 release and Agent Skills ZIP](https://github.com/Alation/alation-plugins/releases/tag/v1.1.0-23c1b1f).

Install the legacy ZIP through your client's plugin upload flow. For Claude Code,
extract the ZIP and load its directory with `claude --plugin-dir /absolute/path/to/alation`.
The current public marketplace installs 2.0, so use the pinned ZIP to retain 1.x.

Both versions use the name `alation`. Review the [migration guide](plugins/alation/MIGRATION.md)
before updating an existing installation. The 1.x CLI source and build scripts
remain at the repository root. The 2.0 source is in **plugins/alation/**.
