---
name: kom360-starting-the-day
description: Opens a Kom360 work session. Reads status, due tasks, revisions and publications due, then says what to do today. Use when starting social media work with Kom360.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...).
metadata:
  version: "0.2.0"
  kom360-guide: "2027-02-02.1"
  homepage: "https://kom360.com"
---

# Starting the day with Kom360

Kom360 keeps the memory of a client's community management (accounts, targets, rules per account, daily caps, journal, posts to approve, editorial strategy, tasks). This skill reads that memory and turns it into a short plan for today. It **starts nothing**: no job, no gesture, no post.

Tools come from the Kom360 MCP server. They are written `Kom360:tool_name`; in Claude Code they show as `mcp__kom360__tool_name` (or under the name given at `claude mcp add`).

## Steps

1. **Status.** Call `Kom360:get_status`. Keep:
   - `runner.key_rights` (which of `read`, `gestures`, `posts` this key has; skip any step below that needs a missing right and say so);
   - `runner.declared_by_agent_at`: if empty, this instance never introduced itself. Call `Kom360:get_onboarding` and follow its `next_step` (`Kom360:declare_instance`, then `Kom360:get_onboarding` again) before anything else;
   - `runner.activity_scope`: `observation` (the default for an instance hosted in the cloud) means gestures, publication runs and `Kom360:get_publications_due` are refused with `observation_only`; readings, audits, post and idea proposals stay open. Only an owner switches the instance to full mode in the Kom360 App: never ask for it to get past a refusal;
   - `instance.timer`: the timer this instance declared (`Kom360:declare_instance` with `timer_minutes`) and whether it went silent;
   - `active_pauses`, `open_incidents`, `accounts` (state, phase), `jobs_today`, `maintenance`, `guide`;
   - `read_only` and `read_only_reason`, if present.
2. **Guide.** If `guide.outdated` is true, call `Kom360:get_onboarding` and read what changed.
3. **Context.** Call `Kom360:get_context` (right `read`, allowed in observation, no job needed): accounts and their rules, editorial strategy, post charter, pillars, publish slots, exclusions, targets (`account` for one account, `targets_limit` and `targets_offset` to page the targets). It is the memory the other skills read before acting.
4. **AI quota.** If your host really shows your usage level (status line, rate limit headers or events), report it with `Kom360:report_ai_quota` (`windows` with `used_percent` and `resets_at`, `source`). Without a reliable figure, report nothing. An answer with `next_step: "wait_until"` or a refusal `ai_quota` means this instance waits until `resume_at`: plan nothing before that time.
5. **What is due.** Call `Kom360:get_tasks_due` (right `gestures`). It also records missed occurrences on the server; that is expected. Keep `due` (with `occurrence.deadline` and `late`), `blocked` (with `reason`, `next_window_start`, `pause`; reasons include `ai_quota` and `observation_only`), `upcoming`, `ideas_to_produce`, `ideas_to_rework`, `sources_due`, `community_cases_to_execute` (cases a person decided in a community, waiting for you), `counts.metrics_due` and `next_step`. A task with several runs a day (`params.per_day`) comes back once per occurrence: nothing to compute on your side.
6. **Post loop** (right `posts` only):
   - `Kom360:get_revision_requests`: variants sent back with a memo;
   - `Kom360:get_publications_due`: the `due` list, and what must wait or is blocked, with the reason.
7. **Write the plan** in the person's language, in this order, and only with facts the tools returned:
   1. Stops first: read-only space, emergency pauses, open incidents, open circuit breakers, maintenance. If any applies to everything, say so and end the plan there.
   2. Tasks due now, earliest deadline first, late ones flagged (task title, type, account, execution mode `assisted` or `autonomous`).
   3. Revisions to answer (count, highest priority first).
   4. Publications due now, and those waiting for an approval.
   5. Ideas: retained ideas to produce (`ideas_to_produce`, with `produce_by`; `late: true` first), ideas sent back or handed over by a person (`ideas_to_rework`), sources to read (`sources_due`).
   6. Communities: decided cases to execute (`community_cases_to_execute`).
   7. Statistics readings due (`counts.metrics_due`).
   8. Blocked tasks with their reason and next window; upcoming tasks.
8. **Ask** which item to start. Point to the matching skill: `kom360-running-engagement` for an engagement, replies, scouting or reading task, `kom360-drafting-posts` for a post proposal or ideas, `kom360-revising-and-publishing` for revisions and publications, `kom360-moderating-a-community` for a moderation task or decided community cases, `kom360-watching-the-website` for a website watch, `kom360-weekly-review` for a review.

## When there is nothing to do

If `due`, `ideas_to_produce`, `ideas_to_rework` and `sources_due` are all empty and `community_cases_to_execute` is zero, there is no work: say so and stop. A timer that asks `Kom360:get_tasks_due` only needs a plain HTTP call and should wake the AI only when one of these lists is not empty (G6, terrain: RX-019). Recurring work lives in Kom360 tasks, visible in the App, not in a local schedule; propose a missing one with `kom360-proposing-changes` (terrain: RX-034).

## Before a network is connected

Check with the person, once per account, before any job: rules set (otherwise every call answers `no_policy`), the account's phase and execution mode, the target approval rule (without it, an unknown target is refused), and the schedule windows (G7, terrain: RX-016, RX-021, RX-025). List what is missing in the plan; do not work around it.

## Plan template

```
Kom360, <organisation>, <date and time, time zone>
Stops: <none | what and since when>
Due now (<n>):
- <deadline> <task title> (<type>, <account>, <mode>) <late?>
Mode: <full | observation> · AI quota: <level, or not reported, or waiting until <time>>
Revisions: <n> · Publications due: <n> (waiting for approval: <n>)
Ideas: to produce <n> · to rework <n> · sources to read <n>
Community cases to execute: <n>
Readings due: <n>
Blocked: <task> (<reason>, next window <time>)
Upcoming: <task> at <time>
Suggested start: <one item, and why>
```

An empty list is a result: say "nothing due" rather than inventing work.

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
