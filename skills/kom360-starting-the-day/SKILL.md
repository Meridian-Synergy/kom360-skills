---
name: kom360-starting-the-day
description: Opens a Kom360 work session. Reads status, due tasks, revisions and publications due, then says what to do today. Use when starting social media work with Kom360.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...).
metadata:
  version: "0.1.0"
  homepage: "https://kom360.com"
---

# Starting the day with Kom360

Kom360 keeps the memory of a client's community management (accounts, targets, rules per account, daily caps, journal, posts to approve, editorial strategy, tasks). This skill reads that memory and turns it into a short plan for today. It **starts nothing**: no job, no gesture, no post.

Tools come from the Kom360 MCP server. They are written `Kom360:tool_name`; in Claude Code they show as `mcp__kom360__tool_name` (or under the name given at `claude mcp add`).

## Steps

1. **Status.** Call `Kom360:get_status`. Keep:
   - `runner.key_rights` (which of `read`, `gestures`, `posts` this key has; skip any step below that needs a missing right and say so);
   - `runner.declared_by_agent_at`: if empty, this instance never introduced itself. Call `Kom360:get_onboarding` and follow its `next_step` (`Kom360:declare_instance`, then `Kom360:get_onboarding` again) before anything else;
   - `active_pauses`, `open_incidents`, `accounts` (state, phase), `jobs_today`, `maintenance`, `guide`;
   - `read_only` and `read_only_reason`, if present.
2. **Guide.** If `guide.outdated` is true, call `Kom360:get_onboarding` and read what changed.
3. **What is due.** Call `Kom360:get_tasks_due` (right `gestures`). It also records missed occurrences on the server; that is expected. Keep `due` (with `occurrence.deadline` and `late`), `blocked` (with `reason`, `next_window_start`, `pause`), `upcoming`, `counts.metrics_due`.
4. **Post loop** (right `posts` only):
   - `Kom360:get_revision_requests`: variants sent back with a memo;
   - `Kom360:get_publications_due`: the `due` list, and what must wait or is blocked, with the reason.
5. **Write the plan** in the person's language, in this order, and only with facts the tools returned:
   1. Stops first: read-only space, emergency pauses, open incidents, open circuit breakers, maintenance. If any applies to everything, say so and end the plan there.
   2. Tasks due now, earliest deadline first, late ones flagged (task title, type, account, execution mode `assisted` or `autonomous`).
   3. Revisions to answer (count, highest priority first).
   4. Publications due now, and those waiting for an approval.
   5. Statistics readings due (`counts.metrics_due`).
   6. Blocked tasks with their reason and next window; upcoming tasks.
6. **Ask** which item to start. Point to the matching skill: `kom360-running-engagement` for an engagement, scouting or reading task, `kom360-drafting-posts` for a post proposal, `kom360-revising-and-publishing` for revisions and publications, `kom360-weekly-review` for a review.

## Plan template

```
Kom360, <organisation>, <date and time, time zone>
Stops: <none | what and since when>
Due now (<n>):
- <deadline> <task title> (<type>, <account>, <mode>) <late?>
Revisions: <n> · Publications due: <n> (waiting for approval: <n>)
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
