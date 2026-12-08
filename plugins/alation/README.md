# Alation Plugin

Bring Alation Console into Claude or Codex. Find data, understand catalog context,
map project requirements to assets, and review proposed changes from your AI
conversation.

Version 2.0 includes the `alation-assistant` skill, an MCP connection to Console,
and the Alation brand assets. One configured plugin ZIP contains the Claude and
Codex manifests. Each person signs in with their own Alation account.

## Start Here

1. **Administrators:** register an OAuth client and build a configured ZIP using
   the [setup guide](docs/setup.md).
2. **Users:** install the ZIP supplied by your administrator, connect Alation in
   your AI client, and sign in.
3. Ask: *Find a table for monthly revenue. Explain its grain and key columns,
   include catalog links, and do not change anything.*

The repository and default release ZIP contain example connection settings.
Configure your tenant URL and registered client ID before distributing or
installing the plugin.

Already using version 1.x? Read the [migration guide](MIGRATION.md) before
upgrading. The CLI-based plugin remains at the repository root, with its
existing installation paths. Version 2.0 is an explicit upgrade.

## What You Can Do

| Task | Example Prompt |
| --- | --- |
| Find and understand data | Find tables for monthly revenue. Compare their grain and key columns, and include catalog links. |
| Map project requirements | Match the input requirements I provide to cataloged tables and columns. Explain the matches and flag gaps. |
| Review documentation gaps | Find tables in a schema with missing descriptions. Draft descriptions from catalog context and show a proposal for review. |

Ask *What can I do with Alation?* for starting points. Available actions depend
on your Alation permissions, enabled features, and configured credentials.

The bundled skill guides four MCP tools:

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

Claude and Codex are the target clients for this release. Other clients may
require their own connection configuration. Contact Alation Support to discuss
your client and use case.

The [setup guide](docs/setup.md) explains the portable and compatibility build
formats. The OAuth extension in `mcp.json` requires support from the consuming
client. It is not a portable OAuth configuration defined by the base Agent
Plugins MCP schema.

## Build and Validate

Python 3.10 or later is required to build a ZIP. Users do not need Python to
install the configured plugin.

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
