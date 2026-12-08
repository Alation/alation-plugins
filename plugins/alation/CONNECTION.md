# Alation Connection

This repository contains example connection settings. An administrator must
configure the tenant URL and manually registered OAuth client ID before
distributing the plugin.

Use `tools/build_plugin.py` to create a configured ZIP. See
[Set Up the Alation Plugin](docs/setup.md) in the source repository.

## Connection Files

| File | Purpose |
| --- | --- |
| `mcp.json` | Portable MCP transport with OpenAI-specific OAuth metadata |
| `.mcp.json` | Claude compatibility connection |
| `.mcp.codex.json` | Codex compatibility connection |

The assistant endpoint is `<tenant-origin>/ai/mcp/assistant/`.
The portable server uses `streamable-http`. Compatibility files use each host's
`http` configuration.

## OAuth

Alation requires manual OAuth client registration. Each user signs in through
the host with their own Alation account.

The OpenAI server extension declares an OAuth client with mode `provided`.
Its client ID is public configuration. A required client secret belongs in the
host's secure connection settings, never in this package.

The portable configuration leaves OAuth endpoints, scopes, and the redirect
to the host and authorization-server discovery. Verify the actual redirect
against the registered client. The optional token authentication method must
match the client registration when specified.

The compatibility files contain local callback ports. They do not establish
the callback used by a hosted or desktop connection.

## Validate in Your Client

Check installation, skill discovery, connection, sign-in, and a tool call
separately. Client-specific OAuth extensions and interactive rendering require
support from the target host.

The OpenAI OAuth extension is outside the published base Agent Plugins MCP
schema. A valid root plugin manifest or successful upload does not prove
that the host supports this extension.
