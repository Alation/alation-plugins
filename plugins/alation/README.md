# Alation Plugin

Bring Alation's data product answers and Console actions into the AI assistant
you choose. Combine them with the project files, conversation, and other tools
already available to that assistant.

Version 2.0 includes the `alation-assistant` skill, an MCP connection to Console,
and the Alation brand assets. Each person signs in with their own Alation account.

## Start Here

1. Add the public [Alation marketplace](https://github.com/Alation/alation-plugins)
   to your AI assistant, or have your administrator make it available centrally.
2. Install **Alation**. The marketplace has one listing, named `alation`, at 2.0.
3. Configure your Alation tenant connection in your AI assistant and sign in with
   your own Alation account. See [Install and Connect](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/install).

Administrators don't need to build a package or publish another marketplace.
Alation requires manual OAuth registration, so an administrator still supplies
the tenant URL and registered client ID through the client's connection setup.
Keep secrets in the client's secure authentication settings.

## Documentation

- [Console in AI Assistants](https://documentation.alation.com/en/latest/console/use-console-in-ai-assistants): Explore use cases and choose where to start.
- [Set Up the Plugin](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/admin-setup): Configure the marketplace, OAuth client, and tenant connection for your team.
- [Install and Connect](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/install): Install Alation, sign in, and check the connection.
- [Use Console in Your AI Assistant](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/using-the-skills): Provide context, review changes, and work with results.
- [Troubleshoot the Plugin](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/troubleshooting): Resolve installation, sign-in, and usage issues.

## Upgrading From Version 1.x

Already using version 1.x? Read the [migration guide](MIGRATION.md) before
upgrading. Version 1.x is end of life. Its historical ZIP remains available from
GitHub Releases, with no maintained build or release pipeline. The public
marketplace installs 2.0 under the same plugin name, `alation`.

## What You Can Do

| Area | Examples |
| --- | --- |
| Data products | Answer business questions with eligible data products. Combine the results with your assistant's other context to draft an analysis or report. Propose and create products, and list them in a marketplace. |
| Search and explore | Find and compare tables, columns, BI objects, documents, queries, and data products. Explore metadata and lineage. |
| Curate the catalog | Update titles, descriptions, tags, custom fields, and stewards. Work with Document Hub documents, manual lineage, and Curation Automation rules. |
| Agent Studio | Create agents, workflows, and schedules by describing your goal. |
| Help and support | Ask Console about Alation product features and APIs, find documentation, troubleshoot problems, and prepare support cases. |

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

Review proposed changes before approving them. Ask for a proposal when you
want to review an edit before execution. Feedback needs separate approval.

Alation stores the conversation and proposals created through the assistant.
Your AI client's conversation storage and data-handling policies also apply.
Downstream data access can use separately configured credentials.

## Client Compatibility

The package includes an Agent Plugins root manifest and OpenAI-specific OAuth
metadata, plus Claude and Codex compatibility manifests. Client support for
installation, authentication, cards, charts, and downloads varies.

We've tested the Alation plugin with Claude and Codex. Its skill follows the
[Agent Skills standard](https://agentskills.io/home), and its connection uses
Model Context Protocol (MCP).

Other assistants that support both standards should work. Authentication setup
and interactive cards vary by client. Contact
[Alation Support](https://documentation.alation.com/en/latest/welcome/About/ManageSupportCases)
to discuss your preferred client and use case.

The [setup guide](docs/setup.md) explains the portable and compatibility build
formats. The OAuth extension in `mcp.json` requires support from the consuming
client. It is not a portable OAuth configuration defined by the base Agent
Plugins MCP schema.

## Build and Validate

Python 3.10 or later is required only for maintainers building release ZIPs.
Marketplace installation does not require Python or a build.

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
- [Releases](https://github.com/Alation/alation-plugins/releases)
- [Agent Plugins](https://agent-plugins.org/)
- [Agent Skills](https://agentskills.io/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
