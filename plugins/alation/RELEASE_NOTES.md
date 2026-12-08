## Alation Plugin 2.0

Bring Alation Console into your AI assistant with one skill and an assistant
MCP connection. Search and curate the catalog, work with data products, create
agents and workflows, and get Alation help. The 2.0 package uses one skill in place of the bundled CLI and
task-specific skills. Version 1.x remains available through the existing source,
installer, and latest-release channel. The public marketplace now installs 2.0.

### Install From the Public Marketplace

Add `https://github.com/Alation/alation-plugins` and install **Alation**. The
marketplace contains one listing, named `alation`, at version 2.0. Administrators
do not need to build a package or publish a separate marketplace.

An Alation administrator still registers the OAuth client and configures the
tenant connection in the host. Each user signs in individually.

Release ZIPs remain available for direct imports and compatibility testing:

- `alation.zip`: root manifest, OpenAI OAuth extension, and Claude and Codex files.
- `alation-compatibility.zip`: compatibility manifests for clients that do not
  support the portable OAuth extension.

These downloads contain example connection settings. Keep secrets out of them.

See [setup instructions](https://github.com/Alation/alation-plugins/blob/main/plugins/alation/docs/setup.md)
and [migration from 1.x](https://github.com/Alation/alation-plugins/blob/main/plugins/alation/MIGRATION.md).

Keep a pinned 1.x release if you need its existing CLI workflows. Version 2
retains the plugin name `alation`, so updating replaces its behavior.
