# Set Up the Alation Plugin

An administrator registers OAuth clients and publishes Alation to the
organization's plugin marketplace. Users install Alation there and sign in
individually.

The public repository's root marketplaces continue to serve the CLI-based 1.x
plugin. The builder creates a separate `alation-console` marketplace for version
2.0. The plugin name remains `alation`.

## Before You Start

You need:

- An Alation tenant with the Console assistant MCP endpoint enabled.
- Permission to register an OAuth client in Alation.
- Permission to distribute or install plugins in the target AI client.
- Python 3.10 or later on the administrator's build machine.

## 1. Register an OAuth Client

Register an OAuth client manually in Alation. Use your client's supported
registration type and register the exact redirect URI used by its connection
flow.

Hosted and local clients can use different redirects. Do not register a local
CLI callback as a substitute for the redirect shown by a hosted client. Use
separate client registrations when required.

Keep the client ID for the build. If the registration requires a client secret,
enter it only in the AI client's secure connection setup. The builder does not
accept secrets.

## 2. Prepare Your Organization's Marketplace

Clone this repository and open **plugins/alation/** from the repository root:

```bash
cd plugins/alation
```

Replace the example tenant and client ID with your registration values:

```bash
python3 tools/build_plugin.py \
  --tenant-url https://catalog.example.com \
  --client-id YOUR_REGISTERED_CLIENT_ID \
  --marketplace-output dist/alation-console
```

The builder writes a configured plugin under **dist/alation-console/plugins/alation/**
and adds both Claude and Codex marketplace catalogs. It leaves the source
templates and the repository's 1.x catalogs unchanged.

Use `--codex-client-id CODEX_CLIENT_ID` if Codex needs a separate registration.
The portable OpenAI connection uses that ID, or the shared `--client-id` when
omitted. Local callback ports default to 8765 for Claude and 8766 for Codex.
Override them with `--claude-callback-port` and `--codex-callback-port` to match
your local registrations. These ports do not configure hosted connections.

The portable connection leaves the token authentication method to discovery.
If your provider or client requires an explicit method, add
`--token-auth-method none`, `client_secret_basic`, or `client_secret_post`,
matching the registration. A client ID does not identify the registration type.
Never pass a secret as a build argument.

## 3. Publish Your Marketplace

Publish the contents of **dist/alation-console/** at the root of a Git repository
that your users can access. Preserve its hidden **.claude-plugin/** and
**.agents/** directories. Follow your organization's repository and plugin
management policies.

The marketplace contains the tenant URL and public client IDs. Keep secrets and
tokens out of it. Share its Git URL with users, or configure the source centrally
through your AI assistant's organization controls.

For hosted libraries that import plugins centrally, use that service's
administrator publishing workflow with the configured **plugins/alation/**
content. Users install the resulting Alation listing from their library.

## 4. Install and Connect

### Claude

Install **Alation** from your organization's marketplace or plugin library.
Connect Alation through Claude's connector settings and sign in with your own
account. Your organization may configure the remote connector centrally, with
each user completing individual sign-in.

### Codex

Select your organization's marketplace in **Plugins** and install **Alation**.
Connect the `alation-assistant` server and sign in with your own Alation account.

If your organization hasn't configured the source centrally, add the Git
marketplace with the CLI. Replace the example URL with your marketplace:

```bash
codex plugin marketplace add https://github.com/YOUR_ORGANIZATION/YOUR_MARKETPLACE.git
```

Restart the desktop app if needed, select the marketplace, and install Alation.
Adding a marketplace does not install the plugin or authenticate your account.

The root `mcp.json` uses OpenAI's provided-client OAuth extension. Verify that
your host retains the tenant and client settings, then test a tool call.

### Claude Code

Add your organization's Git marketplace and install Alation from it:

```bash
claude plugin marketplace add https://github.com/YOUR_ORGANIZATION/YOUR_MARKETPLACE.git
claude plugin install alation@alation-console
```

If your administrator renamed the marketplace, use that name after `@`.
Open `/mcp` in Claude Code, select `alation-assistant`, and complete browser
sign-in. The callback must match your administrator's registration.

### Local Compatibility Builds

Some clients support the compatibility manifests and manual OAuth settings but
do not support the portable server's OAuth extension. Build the same plugin
without the root portable manifest and MCP file for those clients:

```bash
python3 tools/build_plugin.py \
  --format compatibility \
  --tenant-url https://catalog.example.com \
  --client-id YOUR_REGISTERED_CLIENT_ID \
  --output dist/alation-compatibility.zip
```

This format retains `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`,
`.mcp.json`, and `.mcp.codex.json`. It has the same skill and brand assets. Use `--marketplace-output` instead of
`--output` to publish this format through a marketplace.
It does not claim Agent Plugins portable-format conformance.

The local compatibility callback ports default to 8765 for Claude and 8766 for
Codex. Override them with `--claude-callback-port` and `--codex-callback-port`
when needed. Register the actual redirect, including its complete path, for the
specific local client. Those ports do not configure the hosted connection.

## 5. Verify the Connection

Start with this request:

> Find one table I can access and include its catalog link. Do not change anything.

Confirm that the response uses your Alation tenant and includes a working
catalog link. Then test the tasks your users need, including proposal review
and any supported charts or attachments.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Example tenant appears in the configuration | Prepare a configured marketplace before publishing it. |
| Plugin installs but no Alation tools appear | Check that the host supports the packaged MCP format and that the connection is enabled. |
| Sign-in fails | Check the client ID, registration type, exact redirect, and any secret required in the host's secure settings. |
| A card or download is unavailable | Client rendering support varies. Use the returned Console conversation link when available. |
| A requested task is unavailable | Check Alation permissions, enabled features, and downstream credentials. |

Record installation failures separately from connection failures. Share the client
version and error message with Alation Support, without tokens, secrets,
authorization codes, or authorization URLs.
