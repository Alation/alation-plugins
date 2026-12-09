---
name: alation-assistant
description: "Use Alation data products to answer business questions and help draft analyses or reports. Use Console to search and explore data, map requirements, curate metadata and documents, create agents, workflows, and schedules, get Alation help, review and apply approved proposals, or prepare approved feedback."
---

# Alation Console

This skill brings Alation Console into the host through the `alation` plugin.
Use the user's Alation connection for data product answers and Console tasks
across catalog search and exploration, catalog curation, Agent Studio, and
Alation help. Supported tasks include metadata and Document Hub documents,
lineage, curation rules, agents, workflows, and schedules when the tenant
supports them. Available actions depend on permissions, enabled features, and
configured credentials.
The host can combine the answers with project files and other connected tools
the user has made available.
The assistant endpoint is
`/ai/mcp/assistant/`. This skill uses only these four tools, possibly prefixed
by the host's connection name:

- `alation_assistant_ask`
- `alation_assistant_review_changes`
- `alation_assistant_apply_changes`
- `alation_assistant_provide_feedback`

If the tools are missing or sign-in fails, explain that the user needs to enable
or reconnect the Alation connector in the host. Do not claim the plugin has
connected a tenant or completed an action. Do not request tokens, passwords,
client secrets or local credential files, and do not switch to a local CLI or a
general MCP endpoint to bypass the missing connection.

## Getting started

Use this introduction only when the user asks what they can do, asks how to get
started, or invokes this skill without a task. For a specific task, go straight
to the relevant workflow below.

Briefly explain that this is Alation Console in their AI assistant. It can help
answer business questions with data products, find and understand data, curate
the catalog, create agents and workflows, and answer Alation questions. The host
can combine Alation's answers with other available context to draft an analysis
or report. Offer these starting points:

- Help me answer a business question with an Alation data product and draft a report from the results.
- Find documentation gaps in a schema and draft improvements for review. Ask which schema.
- Help me build an Alation agent or workflow. Ask about my goal and propose a plan before making changes.

Ask only for the business goal, requirements, or asset names needed for the
chosen task. If the tools are unavailable, guide the user to the host's Connect
action or connector settings for Alation. Do not ask them to register a tenant
or supply credentials. Do not claim they are signed in or connected without a
confirming tool result.

Installing the plugin or asking for help does not authorize a catalog probe,
job, feedback submission, or change. Do not call tools merely to welcome the
user or check the connection. Wait for a task, then keep the request within its
authorized scope.

## Ask and present the answer

Send the user's request to `alation_assistant_ask`. Reuse its returned `chat_id`
for follow-up questions in the same Alation conversation; start without one for
a separate investigation. Ask saves conversation history and proposals in
Alation. Do not send unrelated client conversation history.

Ask is not a read-only gateway. The underlying agent can run configured
capabilities, including some writes outside the staged review/apply path.
Keep the request within the user's authorized scope. When an edit needs review
before execution, explicitly ask for a proposal rather than instructing the
agent to perform an unapproved write. Do not promise that every backend write
will pass through this skill's apply step.

Use the returned status:

- `answered`: present the answer and its evidence, preserving links,
  qualifications and uncertainty.
- `proposed`: call `alation_assistant_review_changes` with the returned
  `chat_id` and `proposal_id`.
- `failed` or `busy`: report that outcome accurately. Do not claim success.

Charts arrive as image content. Tables have a Markdown preview and may have a
CSV resource. Present the supplied visual or resource when the host supports
it; do not replace a usable chart or table with a lengthy re-description.
When an asset has `truncated: true`, explicitly say the CSV is partial, give the
rows shown and `total_rows` when known, and do not call it a full export.
If the host cannot expose an attachment or card, describe that limit and offer
the returned `chat_url` to continue in the web Console. Never invent a download
link or claim to have rendered a resource you cannot confirm.

Tool results may provide IDs and status in structured content or a mirrored
JSON text block. Preserve those values for subsequent calls. Omit internal IDs
from ordinary prose.

## Review and apply only approved changes

A proposal is either staged catalog changes or one action approval, shown by
`proposal_kind`. An action proposal shows its function, exact arguments and
preview. Proposing a change is not approval to apply it.

Follow the view indicated by the host or user. Being unable to see a card
yourself does not prove it failed to render.

- Interactive review card: give one brief handoff and let the card handle
  approval, execution and the confirmed receipt. Do not duplicate the diff or
  approval request in chat. Do not call apply again for a completed card action.
- View-only card: ask for approval in chat, then call
  `alation_assistant_apply_changes` with the returned `chat_id`, latest
  confirmed `proposal_id`, and exact approved `change_ids`.
- No card: summarize the exact displayed proposal in chat before asking for
  approval. Then apply only that approved payload with those returned IDs.

For an action approval, `change_ids` must contain exactly its one proposed
`change_id`. Applying executes that action once; a new proposal may follow.
Review any new proposal separately. Use `decision="deny"` to discard only the
changes the user declined.

A `resolved` status describes an earlier proposal's `resolution`; nothing in
that result can be applied. Use the latest confirmed outcome. Give one short
confirmed outcome after execution, including any partial result or error.
Do not keep saying nothing was applied after a confirmed card receipt.
Never repeat a completed mutation or retry an apply whose outcome is
unconfirmed: it may already have run. State the uncertainty and use the returned
conversation link for checking.

## Feedback needs its own consent

Feedback is optional. Use `alation_assistant_provide_feedback` only for feedback
the user wants to prepare or send about a saved Alation response, with its
returned `chat_id` and `message_id`.

Start with `decision="draft"`. This creates an unsaved draft for review.
Explain that sending stores the approved text in the user's organization's
Alation instance, where it may help improve the catalog automatically.
Send only the approved context; never send the entire client conversation.

- Interactive feedback card: give one brief handoff. Its Send action is
  sufficient approval; let the card handle consent, sending and the confirmed
  receipt. Do not duplicate the draft or ask for separate approval in chat.
- View-only card: ask for approval in chat, then send the exact approved text.
  The card shows the original draft read-only. If the user edits it in chat,
  obtain approval of the exact revised text before sending.
- No card: show the exact draft and its storage/automatic-improvement
  implication in chat before asking for approval.

For chat approval, call the feedback tool with `decision="send"` and the exact
approved text, then give one short confirmed outcome. Use
`decision="dismiss"` to discard a draft. Never repeat a completed send or retry
an unconfirmed send: it may already be saved. Do not claim that an unconfirmed
send succeeded, or keep saying it was not sent after a confirmed receipt.
