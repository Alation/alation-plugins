# Alation Plugin

Bring Alation Console into your AI assistant. Search and explore data, curate
the catalog, work with data products, create agents and workflows, and get
Alation help from the same conversation.

Version 2.0 includes the `alation-assistant` skill, an MCP connection to Console,
and the Alation brand assets. Each person signs in with their own Alation account.

## Start Here

1. **Administrators:** register OAuth clients and publish a configured marketplace
   using the [setup guide](docs/setup.md).
2. **Users:** install **Alation** from your organization's marketplace, connect
   your Alation account, and sign in.
3. Ask: *Find a table for monthly revenue. Explain its grain and key columns,
   include catalog links, and do not change anything.*

The source and release templates contain example connection settings. Your
administrator configures the tenant URL and registered client IDs before
publishing the plugin for users. No user edits to plugin files are required.

Already using version 1.x? Read the [migration guide](MIGRATION.md) before
upgrading. The CLI-based plugin remains at the repository root, with its existing
marketplaces and installation paths. Version 2.0 uses a separate, opt-in
marketplace. The plugin name remains `alation`.

## What You Can Do

| Area | Examples |
| --- | --- |
| Search and explore | Find and compare tables, columns, BI objects, documents, queries, and data products. Explore metadata and lineage. |
| Curate the catalog | Update titles, descriptions, tags, custom fields, and stewards. Work with Document Hub documents, manual lineage, and Curation Automation rules. |
| Data products | Ask questions against eligible products, propose and create products, and list them in a marketplace. |
| Agent Studio | Create agents, workflows, and schedules by describing your goal. |
| Help and support | Find Alation documentation, troubleshoot problems, and prepare support cases. |

Ask *What can I do with Alation?* for starting points. Available actions depend
on your Alation permissions, enabled features, and configured credentials.

The bundled skill guides four MCP tools. Console uses its Alation capabilities
behind these tools:

- `alation_assistant_ask`
- `alation_assistant_review_changes`
- `alation_assistant_apply_changes`
- `alation_assistant_provide_feedback`

## Authentication and Approvals

An Alation administrator registers the OAuth client manually. The plugin does
not create registrations or include credentials. Client IDs are public
configuration. Keep client secrets and tokens out of the package and enter a
required secret only in your client's secure connection settings.

Review proposed edits before approving them. The ask tool can reach configured
actions beyond staged catalog edits, so disabling the apply tool does not make
the connection read-only. Ask for a proposal when you want to review an edit
before execution. Feedback needs separate approval.

Alation stores the conversation and proposals created through the assistant.
Your AI client's conversation storage and data-handling policies also apply.
Downstream data access can use separately configured credentials.

## Client Compatibility

The package includes an Agent Plugins root manifest and OpenAI-specific OAuth
metadata, plus Claude and Codex compatibility manifests. Client support for
installation, authentication, cards, charts, and downloads varies.

The skill follows the [Agent Skills standard](https://agentskills.io/home), and
the server uses MCP. Claude and Codex are certified. Other compatible AI
assistants should work, though installation, authentication, and interactive
features depend on the client. Contact Alation Support for help with your
client and use case.

The [setup guide](docs/setup.md) explains the portable and compatibility build
formats. The OAuth extension in `mcp.json` requires support from the consuming
client. It is not a portable OAuth configuration defined by the base Agent
Plugins MCP schema.

## Build and Validate

Python 3.10 or later is required to prepare a configured marketplace or ZIP.
Users do not need Python to install Alation from their marketplace.

In a source checkout, open the version 2 package directory first:

```bash
cd plugins/alation
```

Build the unconfigured release template:

```bash
python3 tools/build_plugin.py
```

Run the packaging checks:

```bash
python3 -m unittest discover -s tests -v
```

The builder includes only named plugin files. It excludes development tools,
tests, local configuration, and unrelated files. It writes a SHA-256 checksum
beside the ZIP.

## Links

- [Administrator and user setup](docs/setup.md)
- [Migrate from version 1.x](MIGRATION.md)
- [Connection settings](CONNECTION.md)
- [Releases](https://github.com/Alation/alation-plugins/releases)
- [Agent Plugins](https://agent-plugins.org/)
- [Agent Skills](https://agentskills.io/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
