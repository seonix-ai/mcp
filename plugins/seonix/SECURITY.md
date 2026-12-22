# Security

## Reporting a vulnerability

Email **info@seonix.ai** with the subject `Security: Seonix MCP`. Include the steps to reproduce, the affected endpoint or file, and what you observed. Please do not open a public GitHub issue for a vulnerability.

We acknowledge reports within 3 business days and keep you informed until the issue is resolved. Please give us a reasonable time to fix the problem before disclosing it.

## Scope

- The hosted MCP server at `https://api.seonix.ai/mcp` and its OAuth endpoints (`/oauth/*`, `/.well-known/*`).
- The consent and connect pages at `https://app.seonix.ai`.
- The files in this repository (manifests, skills).

## What this plugin does and does not do

- It contains no executable code: only JSON manifests, Markdown skills and one icon. Nothing runs on your computer.
- It talks only to `https://api.seonix.ai`, with the access you approved once at `https://app.seonix.ai`.
- Tool results mark content that came from your website or the web as untrusted (`"untrusted": true` / `untrusted_source`), and the skills tell the agent not to follow instructions found in that content.
- Write tools (`add_site`, `start_scan`, `apply_fix`, `rollback_fix`, `acknowledge_issue`, `unacknowledge_issue`, `save_article`, `publish_article`, `unschedule_article`, `save_plan`, `set_site_dna`) require the `write` scope and, by the skills' rules, the user's explicit confirmation before each call.

## Revoking access

Open **Account → Agents** at `https://app.seonix.ai/account/agents` and revoke the connection.
