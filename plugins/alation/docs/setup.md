# Set Up the Alation Plugin

Add the public Alation marketplace, install Alation, and connect your Alation
account. Administrators can make the marketplace available centrally. No package
build, source checkout, or separate marketplace is required.

## 1. Add the Public Marketplace

Use this repository as your marketplace source:

```text
https://github.com/Alation/alation-plugins
```

### Claude

Add the marketplace through your organization's plugin controls. Install
**Alation** from the resulting marketplace or library listing. Your organization
can make it available to users or install it through its assignment policy.

### Codex

Add the marketplace through your organization's managed configuration, or
register it with the CLI:

```bash
codex plugin marketplace add https://github.com/Alation/alation-plugins.git
```

Select **Alation Plugins** in **Plugins** and install **Alation**. Restart the
desktop app if needed after adding the source.

### Claude Code

Add the marketplace and install Alation:

```bash
claude plugin marketplace add Alation/alation-plugins
claude plugin install alation@alation-plugins
```

The public catalogs each contain one plugin, named `alation`, at version 2.0.

## 2. Register the OAuth Client

An Alation administrator registers an OAuth client manually. Use the client type
required by your AI assistant and register the exact redirect URI used by that
connection. Hosted and local clients can use different callbacks.

Keep the tenant URL and client ID for the connection setup. Client IDs are
public configuration. Enter any required client secret only in the AI client's
secure authentication settings. Never put a secret or token in the repository,
plugin package, or conversation.

## 3. Configure the Tenant Connection

Configure your AI assistant's Alation connector with:

- Your Alation tenant's assistant endpoint: `https://YOUR_TENANT/ai/mcp/assistant/`.
- The manually registered OAuth client ID for that connection.
- The matching client type and exact callback.

The public plugin's connection files contain example settings. Marketplace
installation does not replace these with your tenant values or authenticate
your account. Configure the connection in the host, separately from the
marketplace source.

For hosted Claude, an organization administrator configures the remote connector
through Claude's connector setup, with the real endpoint and **Use your own
OAuth client** settings. Each user then completes individual sign-in.

For Codex, use the host's supported MCP connection configuration. The local CLI
supports a manually registered client ID when adding an MCP server:

```bash
codex mcp add alation-assistant \
  --url https://YOUR_TENANT/ai/mcp/assistant/ \
  --oauth-client-id YOUR_REGISTERED_CLIENT_ID
codex mcp login alation-assistant
```

Keep one active connection to the intended tenant. Disable an unconfigured
example connection or a duplicate connection through your client's MCP controls.
The skill can use the four assistant tools from the configured connection.

Hosted and local connection controls differ. If your client cannot configure
the tenant endpoint and provided OAuth client, contact Alation Support with the
client version and use case. Do not assume a successful marketplace install
means the connection is ready.

## 4. Verify the Connection

Ask a question about an accessible asset:

> Find one table I can access and include its catalog link. Do not change anything.

Confirm that the response uses your Alation tenant and includes a working
catalog link. Test the tasks your users need, including proposal review and any
supported charts or attachments. Check restricted assets with an account that
should not have access.

## Archived Version 1.x

Version 1.x is end of life. Its build, installer, and release pipeline are retired.
The public marketplace installs 2.0. The historical download is the
[pinned 1.1.0 plugin ZIP](https://github.com/Alation/alation-plugins/releases/download/v1.1.0-23c1b1f/alation.zip)
for existing installations. See the
[migration guide](../MIGRATION.md) before updating an existing installation.

## Maintainer ZIP Builds

The repository retains a ZIP builder for releases and client compatibility
checks. Marketplace administrators and users do not need it. From **plugins/alation/**,
build the release template:

```bash
python3 tools/build_plugin.py
```

For a compatibility archive without the root portable manifest and MCP file,
use the compatibility format:

```bash
python3 tools/build_plugin.py --format compatibility --output dist/alation-compatibility.zip
```

The builder can also insert a tenant URL and public client IDs for a controlled
connection test. It never accepts client secrets. See `--help` for build options.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Version 1.x appears in the marketplace | Refresh the public marketplace source and check its selected Git ref. |
| Example tenant appears in a connection | Configure the real tenant endpoint and registered client in the host. |
| No Alation tools are available | Enable the configured connection and complete individual sign-in. |
| Sign-in fails | Check the client ID, client type, exact redirect, and any required secret in secure host settings. |
| A card or download is unavailable | Rendering varies by client. Use the returned Console conversation link when available. |

Share the client version and safe error text with Alation Support. Exclude
tokens, secrets, authorization codes, and complete authorization URLs.
