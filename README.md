# Kom360 skills for Claude

[Version française](README.fr.md)

Nine Agent Skills that teach Claude to do community management **with Kom360**: the memory of your social accounts (targets, rules per account, daily caps, journal, posts to approve, editorial strategy, tasks), served to your AI through the Kom360 MCP server.

The skills follow Kom360's own logic: the server enforces the rules, a person approves, the AI proposes, and every gesture is reserved before it is made and logged after. They never publish a post that was not approved, never apply a rule or a strategy change by themselves, and stop on emergency pauses and read-only subscriptions.

## The skills

| Skill | What it does | Kom360 tools |
|---|---|---|
| [kom360-starting-the-day](skills/kom360-starting-the-day/SKILL.md) | Opens a work session and says what to do today. Starts nothing. | `get_status`, `get_onboarding`, `declare_instance`, `get_context`, `report_ai_quota`, `get_tasks_due`, `get_revision_requests`, `get_publications_due` |
| [kom360-drafting-posts](skills/kom360-drafting-posts/SKILL.md) | Proposes light post ideas, then writes one variant per network from the strategy, charter and account rules, and submits for approval. | `get_context`, `get_inspiration_sources`, `record_source_check`, `propose_post_idea`, `get_tasks_due`, `start_job`, `get_brief`, `submit_post`, `request_media_preview_upload`, `confirm_media_preview`, `finish_job` |
| [kom360-checking-posts](skills/kom360-checking-posts/SKILL.md) | A 24-point grid before submitting: forbidden topics, account rules, verifiable facts, language, length, voice, media rights, timing. | `get_brief`, `get_context` |
| [kom360-running-engagement](skills/kom360-running-engagement/SKILL.md) | A cautious engagement job: reserve each gesture, respect caps and refusals, record each outcome. | `report_ai_quota`, `get_tasks_due`, `start_job`, `get_brief`, `reserve_action`, `record_action`, `propose_target`, `submit_finding`, `record_audience`, `record_post_metrics`, `report_incident`, `finish_job` |
| [kom360-revising-and-publishing](skills/kom360-revising-and-publishing/SKILL.md) | Answers revision memos, publishes only what Kom360 lists as due, records each publication. | `report_ai_quota`, `get_revision_requests`, `submit_post_revision`, `propose_post_idea`, `request_media_preview_upload`, `confirm_media_preview`, `get_publications_due`, `record_publication`, `report_incident` |
| [kom360-weekly-review](skills/kom360-weekly-review/SKILL.md) | A sourced weekly review from statistics, the journal and pillar shares. Read only. | `get_status`, `get_context`, and the Kom360 REST reads (`/stats`, `/jobs`, `/actions`, `/strategy`) |
| [kom360-proposing-changes](skills/kom360-proposing-changes/SKILL.md) | Turns repeated facts into proposals (rule, strategy block, learning, task, target) that a person accepts or dismisses. | `propose_rule`, `propose_strategy_change`, `propose_learning`, `propose_task`, `propose_target`, `get_brief` |
| [kom360-watching-the-website](skills/kom360-watching-the-website/SKILL.md) | Watches the website: a Lighthouse run on this machine, and the tracked questions asked to AI engines to see whether the site is cited. | `get_tasks_due`, `start_job`, `get_context`, `record_site_audit`, `record_geo_probe`, `propose_geo_question`, `finish_job` |
| [kom360-moderating-a-community](skills/kom360-moderating-a-community/SKILL.md) | Moderates a community the organisation administers: records join requests, pending posts and reports with a proposed decision, alerts a person when in doubt, executes only decided cases. Never a sanction without a person. | `get_tasks_due`, `start_job`, `get_brief`, `submit_community_case`, `raise_community_alert`, `reserve_community_action`, `record_community_action`, `report_incident`, `finish_job` |

Every skill carries the same guardrails ([shared/guardrails.md](shared/guardrails.md)): accept refusals, stop on emergency pauses and on `billing.read_only`, no server answer means no action, never invent an identifier, talk in the person's language and write in the account's language.

## Before you start

1. A Kom360 organisation, with at least one social account and its rules set (otherwise the server answers `no_policy`).
2. An MCP client connected to the Kom360 MCP server, `https://mcp.kom360.com`, in one of two ways:
   - **OAuth sign-in**: the client registers itself, you sign in to Kom360 and approve it on the consent screen, which gives it an AI instance in Kom360;
   - an **AI instance key** (`k360_...`), created in the Kom360 App (AI instances). It is shown once.

   The rights of the instance decide what the skills can do: `read` (status, reviews), `gestures` (jobs, gestures, readings, rule proposals), `posts` (drafting, revising, publishing, strategy proposals).
3. For the REST reads (weekly review, strategy fallback): a `k360_` key. An OAuth sign-in opens the MCP only, not the REST API.

In these skills, tools are written `Kom360:tool_name`. In Claude Code they appear as `mcp__kom360__tool_name` when the server is added under the name `kom360`.

## Install in Claude Code

Connect the MCP server, either with OAuth (then run `/mcp` in Claude Code and sign in):

```
claude mcp add --transport http kom360 https://mcp.kom360.com
```

or with an instance key (keep the key out of any git repository):

```
claude mcp add --transport http kom360 https://mcp.kom360.com --header "Authorization: Bearer k360_..."
```

Then copy the skills:

- for you, in every project: `~/.claude/skills/<skill-name>/SKILL.md`
- for one project, shared with its team through git: `.claude/skills/<skill-name>/SKILL.md`

```
git clone https://github.com/Meridian-Synergy/kom360-skills.git
mkdir -p ~/.claude/skills
cp -r kom360-skills/skills/* ~/.claude/skills/
```

Claude Code picks up skill changes live; if a new skill does not show, run `/reload-skills`. A skill runs when its description matches the request, or by name (`/kom360-starting-the-day`).

The weekly review reads the Kom360 REST API with `curl`: export a `k360_` key as `KOM360_KEY` in the shell that runs Claude Code.

## Install in claude.ai

Custom skills need code execution to be enabled (Settings, Capabilities). On Team and Enterprise plans an owner may have to allow skills for the organisation.

1. Add Kom360 as a custom connector with the URL `https://mcp.kom360.com` and sign in to Kom360 when asked (OAuth); check your plan supports custom connectors.
2. Build the ZIP files: `./scripts/package.sh` writes one `dist/<skill-name>.zip` per skill, with the skill folder at the root of the ZIP, as claude.ai requires.
3. Upload each ZIP: Customize, Skills, "+", Create skill, Upload a skill (or from claude.ai/plugins, depending on your interface).

Without a shell, `kom360-weekly-review` cannot reach the REST statistics: it says so and offers the App's CSV export instead.

## Use in Nod

[Nod](https://github.com/n8n-io/nod), the personal agent from n8n Labs, imports these skills too:

1. Connect Nod to Kom360: in Nod, Apps, "Connect MCP", URL `https://mcp.kom360.com`, method "browser sign-in" (OAuth; Kom360 shows its consent screen). The "access token" method also works with a `k360_` key; do not pick "API key", which Nod sends in an `X-API-Key` header that Kom360 does not read.
2. In Nod, open Settings, Skills, Import, and give a GitHub folder link, for example `https://github.com/Meridian-Synergy/kom360-skills/tree/main/skills/kom360-starting-the-day`. You can also paste the content of a `SKILL.md`.

What to know about Nod's import:

- It fetches **only `SKILL.md`**, not the `references/` files. That is why every `SKILL.md` links its reference files by their raw address (`https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/...`): the agent can read them there. These links work the same in Claude Code and claude.ai.
- It keeps only the `name` and `description` keys of the frontmatter; `license`, `compatibility` and `metadata` are dropped.
- It accepts a body of at most 20,000 characters and strips shell code blocks (`bash`, `sh`, `shell`, `console`, `powershell`) and inline commands. The format check below keeps every `SKILL.md` within these limits.

## Check the format

```
python3 scripts/check_skills.py         # this pack's checks
python3 scripts/check_skills.py --fix   # also re-syncs the shared guardrails into every SKILL.md
```

The script checks the frontmatter (allowed keys, `name` matching its folder, lowercase and hyphens, no reserved word, `description` non-empty, no angle brackets, at most 200 characters), the size of each `SKILL.md`, the links and anchors, references kept one level deep, a table of contents in long references, the Kom360 tool names, the shared guardrails block, and the absence of em dashes. For Nod, it also checks that each `SKILL.md` stays under 20,000 characters, has no shell code block, and links repository files by their raw address (checked against the local file and its anchors).

The 200-character description limit is stricter than the Agent Skills specification (1,024): the claude.ai help article on custom skills states 200, so the pack keeps to it.

A second script, `python3 scripts/check_tool_names.py`, checks that every Kom360 MCP tool named in the pack (written `Kom360:tool_name`, as a call `tool_name(`, or between backticks with the verb of a real tool) exists, and that every `SKILL.md` cites the current guide version in `metadata.kom360-guide`. The reference is `scripts/mcp-tools.json` (40 tools, guide `2027-02-02.1`), generated from the Kom360 API, which the CI cannot reach. When the Kom360 MCP server changes, regenerate it from a local checkout of `kom360-api`:

```
python3 scripts/gen_mcp_tools.py /path/to/kom360-api
```

Official validators used too: `quick_validate.py` from [anthropics/skills](https://github.com/anthropics/skills) (skill-creator) and `agentskills validate` from the `skills-ref` package ([agentskills.io](https://agentskills.io/specification)).

## Sources

- Agent Skills specification: https://agentskills.io/specification
- Claude platform docs, Agent Skills overview and best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Claude Code skills: https://code.claude.com/docs/en/skills
- claude.ai help: https://support.claude.com/en/articles/12512180-using-skills-in-claude and https://support.claude.com/en/articles/12512198-creating-custom-skills
- Kom360 MCP server: `get_onboarding` returns the current guide. If it differs from a skill, the guide wins. The skills follow guide `2027-02-02.1`.
- Field feedback from a pilot: [references/terrain-correspondance.md](references/terrain-correspondance.md) (in French) says, for each lesson, which skill took it or why it stays with the machine's own setup.

## License

MIT, see [LICENSE](LICENSE). Kom360 is a Meridian Synergy product.

## Contributing

Bug fixes and improvements are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
