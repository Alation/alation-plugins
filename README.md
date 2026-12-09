# Alation Plugin

Bring Alation's data product answers and Console actions into the AI assistant
you choose. Combine them with the project files, conversation, and other tools
already available to that assistant.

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

## Documentation

- [Console in AI Assistants](https://documentation.alation.com/en/latest/console/use-console-in-ai-assistants): Explore use cases and choose where to start.
- [Set Up the Plugin](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/admin-setup): Configure the marketplace, OAuth client, and tenant connection for your team.
- [Install and Connect](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/install): Install Alation, sign in, and check the connection.
- [Use Console in Your AI Assistant](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/using-the-skills): Provide context, review changes, and work with results.
- [Troubleshoot the Plugin](https://documentation.alation.com/en/latest/agentstudio/integrations/plugins/troubleshooting): Resolve installation, sign-in, and usage issues.

## Archived Version 1.x

Version 1.x is end of life. It has no maintained build, installer, or release
pipeline. Its historical ZIP remains available for existing installations:

[Download the archived 1.1.0 plugin ZIP](https://github.com/Alation/alation-plugins/releases/download/v1.1.0-23c1b1f/alation.zip).

Use the marketplace for the current plugin. See the
[migration guide](plugins/alation/MIGRATION.md) when moving from 1.x. The 2.0
source is in **plugins/alation/**.
