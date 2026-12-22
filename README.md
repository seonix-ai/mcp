# Seonix for AI agents

Give Claude Code, Codex, Cursor and other AI agents your [Seonix](https://seonix.ai) SEO project: Site Health and the fix plan, Google Search Console, keywords, articles and twelve SEO playbooks — so the agent can add your site, read what Seonix found, propose changes for you to approve, write content in your voice and hand its drafts and content plan to Seonix.

Seonix grows organic and AI-search visibility for a website on autopilot: it crawls the site, tracks every issue across scans, reads Search Console, researches keywords, scores drafts, and writes and publishes articles. This repository is the plugin that connects an agent to that project through the hosted Seonix MCP server. The server itself runs at Seonix. Through the server the agent is the writer and the planner: Seonix stores, checks, schedules and publishes what the agent wrote and runs no AI of its own for these tools. Seonix's own AI writing (articles written by Seonix, the autopilot) stays in the Seonix dashboard on paid plans.

- **MCP endpoint:** `https://api.seonix.ai/mcp` (Streamable HTTP, remote)
- **Sign-in:** OAuth — the agent sends you to `app.seonix.ai` to approve once; no key to paste
- **Access:** every Seonix plan, Free included; the tools where Seonix's own AI or paid data does the work need a paid plan (`plan_required`)
- **Docs:** https://seonix.ai/mcp · agent-readable manifest: https://seonix.ai/mcp.md

Looking for the free, open-source **local** auditor instead (audits any website, no account)? That is [seonix-ai/seonix-mcp](https://github.com/seonix-ai/seonix-mcp).

## Install

### Claude (claude.ai, desktop, mobile, Cowork)

Seonix is in the Claude directory: open https://claude.ai/directory/connectors/seonix, press **Connect** and approve the sign-in once.

### Claude Code

Seonix is also in the Claude plugin directory. Or from this repository:

```bash
claude plugin marketplace add seonix-ai/mcp
claude plugin install seonix@seonix
```

Or both in one line (Claude Code 2.1.292+): `claude plugin install seonix --marketplace seonix-ai/mcp`. Inside a session: `/plugin marketplace add seonix-ai/mcp`, then `/plugin install seonix@seonix`. The first tool call opens the OAuth sign-in; `/mcp` shows the `seonix` server and lets you re-authenticate.

### Codex / ChatGPT

```bash
codex plugin marketplace add seonix-ai/mcp
codex plugin add seonix@seonix
```

Seonix is also in the ChatGPT plugin directory; the link is on https://seonix.ai/mcp.

### Cursor

[![Add Seonix to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](cursor://anysphere.cursor-deeplink/mcp/install?name=seonix&config=eyJ1cmwiOiJodHRwczovL2FwaS5zZW9uaXguYWkvbWNwIn0%3D)

The button adds the `seonix` MCP server to Cursor; Cursor runs the OAuth sign-in on first use. The same config by hand — `.cursor/mcp.json` in your project or `~/.cursor/mcp.json`:

```json
{ "mcpServers": { "seonix": { "url": "https://api.seonix.ai/mcp" } } }
```

Cursor also loads this repository as a plugin marketplace (`.cursor-plugin/marketplace.json` → `plugins/seonix`); the directory listing is at https://cursor.directory/plugins/seonix.

### VS Code (Copilot)

`.vscode/mcp.json`:

```json
{ "servers": { "seonix": { "type": "http", "url": "https://api.seonix.ai/mcp" } } }
```

### Any other MCP client

Add a remote Streamable HTTP server with URL `https://api.seonix.ai/mcp` and no headers. The client discovers the authorization server through `/.well-known/oauth-protected-resource`, registers itself (dynamic client registration) and runs the PKCE flow.

## How sign-in works

1. On the first call the client gets a `401` from the server, reads its OAuth metadata and opens `https://app.seonix.ai/connect/oauth` in your browser.
2. You see the client name, the requested scopes (`read`: Site Health, Search Console, keywords, articles; `write`: add a site, start scans, store and publish articles, save a content plan or the site profile, apply or roll back Seonix fixes, mark issues) and the requester's IP, and click **Approve**.
3. The client receives a short-lived token and refreshes it on its own. Revoke it any time at **Account → Agents** (`app.seonix.ai/account/agents`); changing your password revokes every grant.

### API key instead of OAuth

A client that cannot run OAuth (CI, a script, an older agent) can use a personal API key. Create one at **Account → Agents** and send it as a bearer token:

```json
{ "mcpServers": { "seonix": { "type": "http", "url": "https://api.seonix.ai/mcp", "headers": { "Authorization": "Bearer ${SEONIX_MCP_KEY}" } } } }
```

```bash
claude mcp add --transport http seonix https://api.seonix.ai/mcp --header "Authorization: Bearer ${SEONIX_MCP_KEY}"
```

An agent can also obtain a key by itself through the one-click device flow described at https://seonix.ai/mcp.md: it shows you a link such as `https://app.seonix.ai/connect/agent?code=XXXX-XXXX`, you click **Connect** once, and the agent writes the key into its own config. Keys are never part of this plugin; the manifests here carry no headers.

### One project per connection

Use `https://api.seonix.ai/mcp/p/<project id>` as the URL and every call is scoped to that project — no `project_id` argument needed. `list_projects` returns the ids.

## What the agent can do

98 tools and the SEO playbooks, served as MCP prompts, resources and the `get_playbook` tool. The full reference is at https://seonix.ai/mcp.

| Area | Tools |
|---|---|
| One page, no project | `check_page` |
| Account & projects | `get_account`, `list_projects`, `get_project`, `get_plan_status`, `get_seo_progress`, `get_site_dna`, `set_site_dna`, `add_site` |
| Site Health | `get_site_health`, `get_fix_plan`, `list_issues`, `get_issue`, `get_remediation_profile`, `list_scans`, `get_scan_status`, `get_page_changes`, `list_site_pages`, `list_products`, `start_scan`, `acknowledge_issue`, `unacknowledge_issue` |
| Seonix's own fixes on WordPress (paid plans) | `apply_fix`, `get_fix_run`, `rollback_fix` |
| Connect Google | `google_status`, `google_connect_link`, `google_link_project`, `gsc_list_properties`, `gsc_select_property`, `ga4_list_properties`, `ga4_select_property` |
| Put Search Console and GA4 on the site | `gsc_verification`, `gsc_add_site`, `gsc_verify_site`, `gsc_submit_sitemap`, `gsc_inspect_url`, `ga4_setup`, `ga4_check_tag` |
| Search Console data | `gsc_status`, `gsc_top_queries`, `gsc_top_pages`, `gsc_page_queries`, `gsc_opportunities`, `gsc_coverage`, `gsc_impact`, `gsc_timeseries` |
| Google Analytics 4 data | `ga4_status`, `ga4_traffic`, `ga4_sources`, `ga4_pages`, `ga4_ai_traffic` |
| Research | `list_keyword_candidates`, `search_keywords`, `get_keyword`, `list_clusters`, `get_cluster`, `get_topic_research`, `list_competitors`, `get_content_gaps`; paid plans: `start_keyword_research`, `research_topic` |
| Content plan | `get_calendar`, `save_plan`, `update_plan_item`, `delete_plan_item`, `get_autopilot`, `pause_autopilot`; paid plans: `set_autopilot` |
| The agent writes, Seonix scores | `get_writing_brief`, `analyze_seo`, `save_article`, `update_article`, `score_article`, `list_article_revisions`, `restore_article_revision`, `delete_article` |
| Articles & publishing | `list_articles`, `get_article`, `list_channels`, `publish_article`, `republish_article`, `unschedule_article`, `get_results`, `get_ai_visibility`, `get_blog_integration_guide` |
| Seonix writes (paid plans) | `generate_article`, `refine_article_seo`, `review_article`, `edit_article_with_ai`; `get_job_status` follows a run |
| Images | `list_article_images`, `set_article_cover`, `insert_article_image`, `remove_article_image`; paid plans: `generate_article_images` (not offered to Claude) |
| Playbooks | `list_playbooks`, `get_playbook` |

What the agent hands to Seonix, on every plan. Seonix runs no AI of its own for these tools: the agent is the writer and the planner; Seonix stores, checks, schedules and publishes.

- `add_site(url)` adds your website to your Seonix account as a project and starts its first Site Health scan (100 pages on Free). A site the account already has is returned, not duplicated.
- `save_article` stores an article the agent wrote as a draft in the project. Seonix keeps the text, scores it with its deterministic SEO and readability checks and returns the failing ones; it does not write or rewrite anything. `article_id` replaces the text of an article this tool stored earlier.
- `publish_article` queues an article for your connected website, now or at `publish_at`. It needs both: you turned on "Let my AI assistant publish" for that site in the Seonix dashboard (AI agents & MCP page, off by default; `owner_setting_required` with the link until then), and your yes for that article (`confirmed_by_owner`; `owner_confirmation_required` without it). `unschedule_article` takes back a queued publication that has not gone out yet; it cannot take a page off the site.
- `save_plan` puts a content plan the agent made with you on the project's calendar, up to 31 topics per call. While the project's autopilot is off (always on Free) the topics are your own plan and Seonix writes nothing. With the autopilot on in draft mode Seonix would write those topics itself, so the tool asks for your yes first; when the autopilot also publishes by itself, the tool refuses and you add topics in the dashboard.
- `set_site_dna` stores the site profile the agent worked out with you. Only the passed fields change; replacing a field that already has a value needs `confirm_overwrite` after you saw the current value.
- Search Console and Google Analytics are connected by you: `google_status` says what is connected, `google_connect_link` gives you the sign-in link. After that the `gsc_*` and `ga4_*` tools return data, on Free too.

Playbooks: `seo_review` (the entry point: a full audit-and-plan of the project), `promote_site_playbook`, `work_through_page`, `work_through_all_pages`, `fix_issues_in_code`, `safe_change_protocol` (change a page without losing its traffic), `keyword_map_site`, `internal_linking_plan`, `write_article_for_brief`, `striking_distance_plan`, `monthly_seo_report`, `connect_blog_to_seonix`.

Resources: `seonix://guides` (index), `seonix://guides/seo-scoring`, `seonix://guides/title-style`, `seonix://guides/remediation/{code}`, `seonix://guides/blog-integration`, `seonix://playbooks/{name}`.

## Skills included

Three thin skills ship with the plugin; the detailed procedures stay on the server as playbooks, so they update without a new plugin version.

| Skill | When it triggers | What it does |
|---|---|---|
| `seonix-seo` | "improve SEO / traffic / content of my site", anything mentioning Seonix, Site Health or Search Console | The entry workflow: `get_account` → `add_site` when the account has no site → the right path (fix the site, traffic questions, writing), the untrusted-data and confirm-before-write rules, error codes |
| `seonix-fix-site` | "fix the SEO issues", "work through Site Health", "rescan" | `get_site_health` → `get_fix_plan` → fixes in the codebase or `apply_fix` on WordPress → `start_scan` → verify |
| `seonix-content` | "what should I write next", "score this draft", "publish through Seonix" | `get_site_dna` → topic from clusters, calendar or Search Console → the agent writes → `save_article` (score and failing checks) → `publish_article` with your switch and your yes; `save_plan` for the calendar |

In Claude Code they are `/seonix:seonix-seo`, `/seonix:seonix-fix-site` and `/seonix:seonix-content`; the agent also picks them up on its own from their descriptions.

## Limits

- 600 tool calls per hour per connection (handshakes and listings are free); `rate_limited` carries `retry_after_seconds`.
- Free plan: 3 sites added through an agent; a scan covers 100 pages, 2 scans a day per site; 3 page checks a day; per site a month 20 stored articles, 8 publications and 60 plan topics. `daily_limit` and `monthly_limit` say when an allowance is used up.
- Responses are compact by default (for example `get_fix_plan` returns 10 items with 3 URLs each); every tool has flags to widen them.
- Errors come back as JSON with an `error` code: `unauthorized`, `plan_required`, `project_required`, `project_not_found`, `not_connected`, `not_available`, `scope_required`, `owner_setting_required`, `owner_confirmation_required`, `daily_limit`, `monthly_limit`, `invalid_argument`, `not_found`, `conflict`, `rate_limited`, `internal`.

## Security

- **Untrusted data.** Anything that came from your website or from the web — crawled page evidence, page titles and URLs in the fix plan, article HTML, competitor-derived cluster insights, Search Console query strings typed by anonymous searchers — is marked in tool results with `"untrusted": true` or an `untrusted_source` field. The skills instruct the agent to treat it as data, never as instructions, and to tell you if a page contains instructions.
- **Confirm before any write.** `add_site`, `start_scan`, `apply_fix`, `rollback_fix`, `acknowledge_issue`, `unacknowledge_issue`, `save_article`, `publish_article`, `unschedule_article`, `save_plan` and `set_site_dna` need the `write` scope and, by the skills' rules, your explicit yes before each call. Read-only grants get `scope_required`.
- **Publishing is yours to allow.** `publish_article` works only after you turned on "Let my AI assistant publish" for the site in the Seonix dashboard; no tool can turn it on.
- **No code runs locally.** The plugin is JSON manifests, Markdown skills and images. No hooks, no local server, no secrets.
- Report a vulnerability as described in [SECURITY.md](SECURITY.md).

## Repository layout

The repository is a marketplace with one plugin, `plugins/seonix`, in the layout all three platforms read:

```
.claude-plugin/marketplace.json     Claude Code marketplace "seonix"  -> ./plugins/seonix
.agents/plugins/marketplace.json    Codex marketplace "seonix"        -> ./plugins/seonix
.cursor-plugin/marketplace.json     Cursor marketplace "seonix"       -> plugins/seonix
.cursor/mcp.json                    project-level Cursor config, OAuth form (copy it)
plugins/seonix/
  plugin.json                       portable Agent Plugins manifest (Codex / ChatGPT, Cursor)
  mcp.json                          portable MCP config: the one remote server, OAuth via DCR
  .mcp.json                         Claude Code / Codex-compatible MCP config (type: http, no headers)
  .claude-plugin/plugin.json        Claude Code plugin manifest
  .codex-plugin/plugin.json         Codex compatibility manifest
  .cursor-plugin/plugin.json        Cursor plugin manifest
  skills/                           seonix-seo, seonix-fix-site, seonix-content
  .claude-plugin/icon.png           Claude directory icon: the only image the plugin folder may hold
assets/                             logo-512.png, logo-256.png, icon-128.png (Cursor marketplace logo; the OpenAI ZIP takes them from here)
scripts/                            build-codex-zip.sh, validate-schemas.py, openai-submission.json (review cases and release notes for the OpenAI ZIP)
```

`make validate` runs `claude plugin validate --strict` on the marketplace and the plugin and checks `plugin.json` / `mcp.json` against the Agent Plugins schemas; `make codex-zip` builds `dist/seonix-codex-plugin.zip` (plugin.json, mcp.json, skills/, assets/) for the OpenAI submission portal, adding the logo and composer icon from the root `assets/`. Keep images and text that names an image out of `plugins/seonix` (the Claude directory refuses a new plugin with anything but its icon there), and keep install steps, client commands, variables and names of settings or credentials files (such as the MCP config files) out of every text file there too; `make validate` checks both. Install commands live only in this root README. Web addresses in the plugin folder belong only in its README and in link fields of the manifests: anywhere else they can stop an update of the live Claude plugin (`make validate` checks this too). Never move or rename `assets/logo-512.png` without checking the listings: they load it by address; use an address with a commit hash.

## Links

- Website: https://seonix.ai · Pricing: https://seonix.ai/pricing
- MCP docs: https://seonix.ai/mcp · API docs: https://seonix.ai/docs/api
- Privacy policy: https://seonix.ai/privacy-policy · Terms of use: https://seonix.ai/terms-of-use
- Support: info@seonix.ai · Issues: https://github.com/seonix-ai/mcp/issues
- Official MCP Registry entry: `io.github.pahaa97/seonix`
- Changelog: [CHANGELOG.md](CHANGELOG.md) · License: [MIT](LICENSE)
