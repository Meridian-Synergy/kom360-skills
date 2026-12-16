---
name: kom360-weekly-review
description: Writes a Kom360 weekly review from statistics, the journal and pillar shares, with sources. Read only. Use for a weekly report, a performance review, or what worked this week.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the read right; the full review uses the Kom360 REST API (api.kom360.com), which takes a k360_ key only, and a shell with curl, as in Claude Code.
metadata:
  version: "0.2.0"
  kom360-guide: "2027-01-16.1"
  homepage: "https://kom360.com"
---

# Weekly review

A factual review of the last ISO week (Monday to Sunday, in the account's time zone), or of the period the person names. **It writes nothing in Kom360.** Any change it suggests goes through `kom360-proposing-changes`, as a proposal a person accepts or dismisses.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`).

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## Where the numbers come from

The MCP tools serve the work of the day; the history is on the REST API, readable with an AI instance key `k360_...` (right `read`). An OAuth sign-in opens the MCP only, not the REST API. Routes and fields: [references/rest-reads.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-weekly-review/references/rest-reads.md).

- **With a shell (Claude Code)**: the key in the `KOM360_KEY` environment variable, never printed, never written to a file in a repository. Use the REST reads.
- **Without a shell (claude.ai)**: only `Kom360:get_status` (today's jobs, incidents, pauses) and `Kom360:get_context` (right `read`, no job: strategy with its pillars and validated learnings, charter, publish slots). Say plainly that the weekly figures are not reachable from here, and offer the CSV export of the Kom360 App or a run from Claude Code.

## Steps

1. `Kom360:get_status`: organisation id, accounts, open incidents, active pauses, `read_only`. Then `Kom360:get_context`: the strategy the week is measured against (pillars and target shares, network goals, validated learnings).
2. Compute the period bounds (`from` inclusive, `to` exclusive) from the calendar, never by hand-typing dates; say which week it is.
3. Read, per account (REST, see the reference):
   - gestures done against followers gained and replies received: `stats/gestures-audience?interval=week`;
   - audience curve and 7-day change: `stats/accounts/{id}`;
   - posts published in the period, ranked: `stats/posts?sort=engagement`;
   - pillar shares against targets (30 days): `stats/pillars`;
   - journal: `jobs` (statuses, summaries, missed ones) and `actions` (refused, failed, `failed_silent`).
4. Write the review in the person's language:

```
Kom360 weekly review, <organisation>, week <ISO week> (<from> to <to>, <time zone>)
Per account:
- Audience: followers <start> to <end> (<change>), or "not measured"
- Gestures done: <total> (<by type>); replies received: <n>
- Posts published: <n>; best: "<title>" (<metric> on day <d>), weakest: ...
- Pillars (30 days): <pillar> <actual>% for <target>% target, ...
- Journal: jobs done <n>, skipped <n>, failed <n>, missed <n>; incidents: <list>
What stands out: <2 to 4 facts, each with its source route>
Not measured: <gaps>
Suggestions (to propose, not applied): <0 to 3, each with its evidence>
```

## Reading rules

- A gap stays a gap: `null` or `not_measured` is written "not measured", never 0. Only gestures have true zeros.
- Name the source of every figure (route and period). Count what was read against what exists (for example "12 of 14 published posts have a reading").
- A week is a small sample. A pattern becomes a learning only through `Kom360:propose_learning`, which needs at least 8 measured variants published over at least 14 days: do not present a single week as a rule.
- Followers gained are not caused by gestures just because both happened in the same week: say "at the same time", not "because".

<!-- kom360:guardrails:start -->
## Guardrails (shared by every Kom360 skill)

- The server enforces, the person decides. A refusal (`refused: true`, with a `code` and a `message`) is a normal answer: accept it, tell the person, never work around it. Do not retry the same gesture elsewhere, and do not reword a text only to slip past `duplicate_text`.
- Emergency stops: `paused_organisation`, `paused_network`, `paused_activity`, `paused_runner`, `account_paused`, `circuit_open`. Close any open job with `Kom360:finish_job` and stop. Nothing resumes until a person lifts the stop in the Kom360 App.
- Read-only subscription: a refusal with code `billing.read_only`, or any answer carrying `read_only: true`, means the space is read only (reason in `read_only_reason`). Close the open job with `Kom360:finish_job`, do nothing else, and tell the person: only a resumed subscription reopens the space.
- Missing key right (`key_right_missing`, with `required_right`): stop that branch and tell the person which right the key lacks.
- No answer from the server (timeout, 5xx, unknown host) means no action. If `Kom360:record_action` gets no answer after a gesture was made, replay it with the same token: it is idempotent.
- Never invent an identifier (`readable_id` such as `ig-123`, a variant, post or task id): report exactly what the server returned.
- Never store or pass on a password, a cookie or a verification code; never send an unsolicited private message; never hide who is acting.
- First warning from a network (captcha, login prompt, locked account, warning): `Kom360:report_incident`, then `Kom360:finish_job`, then stop.
- Language: talk to the person in their language; write public text in the account's language (`get_brief.account.languages`).
- If `guide.outdated` is true in `Kom360:get_status` or `Kom360:get_brief`, call `Kom360:get_onboarding` and follow the newer guide wherever it differs from this skill.
<!-- kom360:guardrails:end -->
