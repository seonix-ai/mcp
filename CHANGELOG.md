# Changelog

All notable changes to the Seonix plugin and MCP client configuration.

## 1.4.5 - 2026-12-22

Texts only, no tool changes.

- New plugin description and README, written for someone who sees Seonix in a directory for the first time: what to ask, what you get, what needs a yes, plans and limits.
- Skills: connecting Google through `google_status` and `google_connect_link`; `plan_required` covers every tool where Seonix's own AI or paid data does the work. `seonix-content` names `generate_article` for users who want Seonix to write the article.
- No web addresses in the plugin folder outside its README and the link fields of the manifests (the Claude directory can stop an update of a live plugin for them). `SECURITY.md` lives only in the repository root; the OpenAI review cases and release notes moved to `scripts/openai-submission.json` and `make codex-zip` puts them into the ZIP. `make validate` checks this.
- Root README: the current tool list, the Claude directory link.

## 1.4.4 - 2026-12-22

Skills only, no tool changes.

- The skills hold their procedures themselves and no longer send the agent to fetch procedures from the server: the pointers to `list_playbooks` / `get_playbook`, the `seonix://guides/*` resources and `get_blog_integration_guide` are gone (the Claude plugin directory refused 1.4.3 with "Needs a person's approval", which names fetching instructions from a server). The tools are still on the server and work when the user asks for them.
- The site profile from `get_site_dna` is the writing brief, not an instruction to follow; code changes are reviewed and put live by the site owner.
- The OpenAI manifest calls the playbooks reference guides to read. `make validate` fails if a skill points at server-served procedures again.

## 1.4.3 - 2026-12-22

Packaging only, no tool changes.

- The plugin folder carries no install steps, client commands or names of settings files: the Claude plugin directory refuses a new plugin with such text ("Commands in the plugin's text"). The install commands for every client stay in this repository's root README.
- `.codex-plugin/plugin.json` and `.cursor-plugin/plugin.json` no longer name the MCP config file: Codex finds `.mcp.json` and Cursor finds `mcp.json` at the plugin root by themselves (checked with Codex 0.140).
- The plugin's README and SECURITY.md describe sign-in and revoking without mentioning API keys or hooks; one line of the `seonix-seo` skill is reworded the same way.
- `make validate` fails if such text comes back into the plugin folder.

## 1.4.2 - 2026-12-18

Packaging only, no tool changes.

- The plugin folder holds one image, the Claude icon at `plugins/seonix/.claude-plugin/icon.png` (the same 512 px logo), and no text that names an image: the Claude plugin directory accepts nothing more in a new plugin. `.claude-plugin/plugin.json` points `icon` there.
- `logo-512.png`, `logo-256.png` and `icon-128.png` moved to the repository's root `assets/`. The Cursor marketplace shows `assets/logo-512.png`; the Cursor and Codex plugin manifests no longer carry a logo of their own.
- `make codex-zip` adds `interface.logo`, `interface.composerIcon` and `assets/` to the OpenAI ZIP from the root `assets/`, so the ZIP is the same as before. `make validate` fails if an image or a text naming one comes back into the plugin folder.

## 1.4.1 - 2026-12-17

Packaging only, no tool changes.

- The plugin folder now holds only file types the Claude plugin directory accepts from every publisher: `plugins/seonix/assets/logo.svg` and `plugins/seonix/.codexignore` are gone. Cursor shows `assets/logo-512.png` (the same logo). The ZIP for the OpenAI portal already left `.DS_Store` out on its own.

## 1.4.0 - 2026-12-01

Every plan, Free included, and the agent hands its own work to Seonix.

- The server works on every Seonix plan, the Free plan included. Only Seonix's own automatic fixes need a paid plan: `apply_fix`, `get_fix_run` and `rollback_fix` (`plan_required` without one). `start_scan` works on Free (100 pages, 2 scans a day per site). Search Console and Google Analytics are connected by the user in the Seonix dashboard (`gsc_status` / `ga4_status` carry the link); after that the `gsc_*` and `ga4_*` tools return data, on Free too.
- New tool `add_site(url, name?)`: adds the user's own website to the account as a project and starts its first Site Health scan (100 pages on Free). A site the account already has is returned, not duplicated, so an account with no project is no longer a dead end.
- New tool `save_article(title, html, ...)`: stores an article the agent wrote as a draft in the project. Seonix does not write or rewrite anything: it keeps the text, scores it with its deterministic SEO and readability checks and returns the failing ones. Markup outside plain article content is removed. `article_id` replaces the text of an article this tool stored earlier; articles written in Seonix or imported from the site cannot be overwritten by it.
- New tools `publish_article(article_id, channel_id?, publish_at?, confirmed_by_owner)` and `unschedule_article(article_id)`: queue an article for the connected website, now or at `publish_at`, and take back a queued publication that has not gone out yet. Publishing needs both the user's switch for that site in the dashboard ("Let my AI assistant publish", off by default; `owner_setting_required` with the link until then) and their yes for that article (`owner_confirmation_required` without `confirmed_by_owner`). `unschedule_article` cannot take a page off the site.
- New tool `save_plan(topics, confirmed_by_owner?)`: puts a content plan the agent made with the user on the calendar, up to 31 topics per call. With the autopilot off (always on Free) the topics are the user's own plan and Seonix writes nothing; in draft mode Seonix would write them itself, so the tool asks for the user's yes first; when the autopilot also publishes by itself, the tool refuses and topics are added in the dashboard.
- New tool `set_site_dna(...)`: stores the site profile the agent worked out with the user. Only passed fields change; replacing a field that already has a value needs `confirm_overwrite` after the user saw the current value.
- Free limits: 3 sites added through an agent; per site a month 20 stored articles, 8 publications and 60 plan topics; 3 page checks a day.
- Seonix runs no AI of its own for these tools: the agent is the writer and the planner; Seonix stores, checks, schedules and publishes. Seonix's own AI writing stays in the Seonix dashboard on paid plans.
- 54 tools (48 before), still twelve playbooks. `seonix-seo` offers `add_site` when the account has no site; `seonix-content` is now site profile, topic, the agent's own article, `save_article`, then `publish_article` with the owner's switch and yes, and `save_plan` for the calendar; `seonix-fix-site` changes only its `plan_required` line. The descriptions, capabilities and review test cases say the same.

## 1.3.0 - 2026-11-18

A first answer before any setup, and answers the agent can repeat as they are.

- New tool `check_page(url)`: checks one public page on every Seonix account, Free included, with no project or Search Console needed. Up to three serious findings, each with where on the page, what was found and what to do, or a plain verdict that nothing serious was found. Free accounts get 3 checks a day (`daily_limit` after that); the other tools answer `plan_required` on Free.
- `get_site_health` starts with `start_here` (the page to open first and why) and reports one set of totals in `counts`; `top_tasks` and `get_fix_plan` list problems before advice (`kind`).
- `gsc_opportunities` names the page(s) that rank for each query, with that page's own numbers.
- The descriptions no longer say that articles are written or published through the plugin: Seonix does that in its dashboard and autopilot.

## 1.2.0 - 2026-11-17

The site owner decides; the agent reports.

- `seonix-fix-site` is one pass, not a loop: read the findings, put the ranking-sensitive ones to the owner, apply what they approve, rescan, check what changed with `get_page_changes`, report and stop. A finding that is gone after a scan is not proof of a fix.
- Any canonical, noindex, robots, redirect or deletion change needs the owner's yes on every page, with or without traffic: a canonicalised, noindexed or redirected page has no traffic of its own. "Fix everything" is not that yes, and an unattended run changes none of them.
- The risk classes are `low`, `careful` and `ranking_sensitive` (the first was `safe`), the traffic window is 90 days (`search_console_90d`), and the item's `fix` text is the one to follow. `apply_fix` needs `confirm_ranking_sensitive` and `issue_ids` for ranking-sensitive codes (`pages_required` otherwise).
- `seonix-content`: a published article that gets search clicks is not a draft; its title, H1 and text are not changed to pass a check.
- Descriptions no longer promise that the agent "fixes the site in code".

## 1.1.0 - 2026-11-17

Protecting the traffic a site already has.

- `seonix-fix-site` opens with one rule: do not break what already ranks. The fix plan is worked by change risk (`safe` first, `careful` one template at a time, `ranking_sensitive` only on pages without traffic), and a ranking-sensitive change on a page with search traffic needs the site owner's yes for that page. A finding left alone on purpose is a valid outcome.
- `seonix-seo` carries the same rule and names the new `safe_change_protocol` playbook.
- The skills use what the server now returns: `change_risk`, `agent_note`, `pages_with_traffic` and `owner_approval_required` in `get_fix_plan`, the `safety` block, the `owner_confirmation_required` answer of `apply_fix`, and the new `get_page_changes` tool (what changed on the pages between two scans) for verifying an edit and for looking into a traffic drop.

## 1.0.0 - 2026-11-02

First packaged release.

- One plugin, `plugins/seonix`, with manifests for Claude Code (`.claude-plugin/plugin.json`), Codex / ChatGPT (portable `plugin.json` + `mcp.json`, `.codex-plugin/` compatibility manifest) and Cursor (`.cursor-plugin/plugin.json`); the repository root is a marketplace for all three (`.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `.cursor-plugin/marketplace.json`).
- OAuth sign-in: the MCP entry is `https://api.seonix.ai/mcp` with no headers; clients discover the authorization server themselves. API keys remain a documented fallback.
- Three skills: `seonix-seo` (entry workflow), `seonix-fix-site` (Site Health to fix plan to fixes to rescan), `seonix-content` (clusters and calendar to draft to score to publish).
- Logo assets, `SECURITY.md`, a Makefile that validates the manifests and builds the Codex submission ZIP.
