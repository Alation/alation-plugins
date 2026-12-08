# Set Up the Alation Plugin

An administrator configures one plugin ZIP for the organization's Alation tenant.
Users install that ZIP and sign in individually.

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

## 2. Build Your Organization's ZIP

Clone this repository or download its source archive. Open **plugins/alation/**
from the repository root:

```bash
cd plugins/alation
```

Replace the example tenant and client ID with your registration values:

```bash
python3 tools/build_plugin.py \
  --tenant-url https://catalog.example.com \
  --client-id YOUR_REGISTERED_CLIENT_ID \
  --output dist/alation-configured.zip
```

The builder appends `/ai/mcp/assistant/` to the tenant origin. It writes the
connection settings into the ZIP without changing the repository templates.

Use `--codex-client-id` if Codex needs a different registration:

```bash
python3 tools/build_plugin.py \
  --tenant-url https://catalog.example.com \
  --client-id CLAUDE_CLIENT_ID \
  --codex-client-id CODEX_CLIENT_ID \
  --output dist/alation-configured.zip
```

The portable OpenAI connection uses the Codex client ID. It defaults to the
shared `--client-id` value when a separate ID is omitted.

The portable connection leaves the token authentication method to discovery.
If your provider or client requires an explicit method, add
`--token-auth-method none`, `client_secret_basic`, or `client_secret_post`,
matching the registration. A client ID does not identify the registration type.
Never pass a secret as a build argument.

The ZIP contains your tenant URL and public client IDs. Distribute the configured
ZIP through your organization's approved plugin channel. The public release ZIP
remains an unconfigured template.

Version 2.0 releases are opt-in and do not replace the repository's 1.x
latest-release channel. Choose the version 2 assets from the Releases page or
build them from this directory.

## 3. Install and Connect

### Claude

Upload the configured ZIP through your organization's plugin management flow,
or have your administrator make it available to users. Confirm that **Alation**
and the `alation-assistant` skill are present.

Connect Alation through Claude's connector settings and sign in with your own
Alation account. If Claude requires the MCP URL or registered client details
separately, use the values supplied by your administrator.

### Codex

Upload the configured ZIP through the supported plugin management flow for your
workspace. Confirm that **Alation** and the `alation-assistant` skill are present,
then connect and sign in with your own Alation account.

The root `mcp.json` uses OpenAI's provided-client OAuth extension. Successful
upload does not establish that the host retained the connection settings.
Verify connection and a tool call separately.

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

This ZIP retains `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`,
`.mcp.json`, and `.mcp.codex.json`. It has the same skill and brand assets.
It does not claim Agent Plugins portable-format conformance.

The local compatibility callback ports default to 8765 for Claude and 8766 for
Codex. Override them with `--claude-callback-port` and `--codex-callback-port`
when needed. Register the actual redirect, including its complete path, for the
specific local client. Those ports do not configure the hosted connection.

## 4. Verify the Connection

Start with this request:

> Find one table I can access and include its catalog link. Do not change anything.

Confirm that the response uses your Alation tenant and includes a working
catalog link. Then test the tasks your users need, including proposal review
and any supported charts or attachments.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Example tenant appears in the configuration | Build a configured ZIP before distributing it. |
| Plugin uploads but no Alation tools appear | Check that the host supports the packaged MCP format and that the connection is enabled. |
| Sign-in fails | Check the client ID, registration type, exact redirect, and any secret required in the host's secure settings. |
| A card or download is unavailable | Client rendering support varies. Use the returned Console conversation link when available. |
| A requested task is unavailable | Check Alation permissions, enabled features, and downstream credentials. |

Record upload failures separately from connection failures. Share the client
version and error message with Alation Support, without tokens, secrets,
authorization codes, or authorization URLs.
