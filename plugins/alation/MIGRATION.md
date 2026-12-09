# Migrate from Version 1.x

Version 2 brings Alation Console into your AI client through the assistant MCP
endpoint. Within this package, one `alation-assistant` skill takes the place of
the bundled CLI and task-specific skills.

The public marketplace now installs version 2.0 from **plugins/alation/**.
Version 1.x is end of life. Its historical ZIP remains available for existing
installations, but its build, installer, and release pipeline are retired.

## Before You Upgrade

The archived version 1.1.0 release is available at
[v1.1.0-23c1b1f](https://github.com/Alation/alation-plugins/releases/tag/v1.1.0-23c1b1f).
Download [that release's plugin ZIP](https://github.com/Alation/alation-plugins/releases/download/v1.1.0-23c1b1f/alation.zip).
The unpinned public marketplace now selects version 2.0. Client update policies
determine when an existing marketplace installation receives the new version.

Version 2 keeps the plugin name `alation`. Updating to it replaces the installed
plugin's behavior. It is not a second plugin that runs beside 1.x under the
same name.

## What Changes

| Version 1.x | Version 2.0 |
| --- | --- |
| Bundled Python CLI | Remote Console assistant MCP connection |
| Task-specific skills and session hook | One `alation-assistant` skill |
| CLI-managed OAuth setup | Administrator registration and host-managed user sign-in |
| Local credential and token files | Host-managed connection credentials |
| Product and API help through a dedicated skill | Product and API help through Console |

Version 2 is not a command-for-command replacement for every CLI operation.
Available tasks depend on Console capabilities, permissions, features, and
credentials. Verify the workflows you need before upgrading your organization.

## Upgrade

1. Have an Alation administrator register OAuth clients for the target hosts
   and configure the tenant connection using the [setup guide](docs/setup.md).
2. Keep the 1.x release archive or pinned tag for rollback.
3. Install Alation from the public marketplace through your client's update flow. Confirm
   that it loads the 2.0 version and the `alation-assistant` skill.
4. Connect Alation in the host and sign in with your own account. Do not copy
   CLI token files into the plugin or paste authorization redirects into chat.
5. Test a catalog question and the workflows your organization needs before
   making the update available more widely.

If you installed 1.x as standalone Agent Skills, updating the plugin does not
update those separate files. Use your client's skill management to remove or
disable the old skills when you migrate. Keep one active route for each task.

## Recover an Existing Installation

If you need to recover an existing installation, use the client's plugin
management to restore the archived 1.x ZIP. This restores an end-of-life version. Reconnect using the 1.x instructions. A version 2 host connection does
not establish that the CLI is signed in.
