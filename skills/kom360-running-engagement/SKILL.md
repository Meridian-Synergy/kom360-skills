---
name: kom360-running-engagement
description: Runs a cautious Kom360 engagement job. Reserves each like, follow or comment before doing it, respects caps and refusals, logs every outcome. Use for engagement, scouting or reading tasks.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the gestures right, and a browser session the person opened.
metadata:
  version: "0.1.0"
  homepage: "https://kom360.com"
---

# Running an engagement job

One job at a time, one gesture at a time, **always with a token**. The server holds the caps, the schedule, the targets and the journal; this skill asks before each gesture and records what happened. An empty job is a valid result: never widen the criteria to make numbers.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`). Refusal codes: [references/refusals.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-running-engagement/references/refusals.md).

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## 1. Open the job

- From a task: `Kom360:get_tasks_due`, then `Kom360:start_job` with the `task_id` of a `due` item. Never force a `blocked` one.
- Without a task: `Kom360:start_job` with `type` (`engagement`, `scouting`, `replies`, `publish`, `audit`, `fast_watch`) and `account`.
- Always pass `open_sessions`: only the networks where a session is really open in this instance's browser.
- A refusal here (`runner_busy`, `outside_schedule`, `no_policy`, `already_done`, a pause...) ends the skill cleanly: report it, it is not an error.

## 2. Read the brief

`Kom360:get_brief` with the job id. Keep: `account.execution_mode` (`assisted` or `autonomous`), `account.phase` (in phase `read`, no visible gesture at all: readings and scouting only), `account.languages`, `account.comment_autonomous_max_words`, `remaining_today`, `remaining_today_total`, `first_day`, `schedule`, `targets` (approved, least solicited first), `exclusions`, `policy.guidance`, `network_note`, `findings`, `metrics_due`, `strategy.forbidden_topics`.

## 3. For each gesture

1. **Prepare** in the browser, by the interface only: open the post, read it, check its date and language, check the target is in `targets` (or matches the account's approval criteria in autonomous mode), draft the text for a comment or reply.
2. **Reserve**: `Kom360:reserve_action` with `job`, `target` (uuid or `readable_id`), `gesture` (`follow`, `like_post`, `like_comment`, `comment`, `reply`, `share`, `publish`, `dm_reply`), `url`, `post_published_at`, and for a comment or reply `text` and `criteria.language` (the post's language; required). If you already acted with this author, add `criteria.author_posts_since_last` (a number or `"unknown"`).
3. **Read the answer**:
   - `granted: true` with a `token`: go on.
   - `human_confirmation_required` with `reservation_id` (assisted mode, or a comment above `comment_autonomous_max_words`): ask the person to confirm in the Kom360 App, then call `Kom360:reserve_action` again with `reservation`. Still pending: same answer, wait. `human_declined`: drop it.
   - Any other refusal: do not do the gesture. Note the code. Never try the same gesture on another post or account to get around it.
4. **Act once**: one click on the action button, never a second try. Type only after checking the active window is the browser; if keystrokes went elsewhere, send nothing and report `input_misdirected`.
5. **Record**: `Kom360:record_action` with the `token`, `status` (`done`, `skipped`, `failed`, or `failed_silent` when the gesture looked done but is not visible), `evidence` (what was seen after the click) and the `text` actually posted. Two `failed_silent` the same day open the account's circuit breaker.
6. **Wait** a random time between `gap_seconds.min` and `gap_seconds.max` before the next gesture.

## 4. Along the way

- A new account worth following later: `Kom360:propose_target` (a person approves it; report the `readable_id` the server returns).
- A post worth a gesture later: `Kom360:submit_finding`.
- Our own counters, when the task asks: `Kom360:record_audience` (`measured`, `rounded` when the network shows "1.2k", `not_measured` with no counter when unreadable). Post statistics due: `Kom360:record_post_metrics` per `metrics_due` item. A gap stays a gap: never write a zero you did not read.

## 5. Close

`Kom360:finish_job` with `done`, `skipped` or `failed` and a short factual summary: gestures done per type, refusals by code, targets proposed, readings recorded, anything odd. Then tell the person the same in their language.

## Comment style

Short and specific (2 to 6 words that show the post was read), positive, in the post's language, never the same formula twice. A one-word comment ("Bravo!") very rarely. Nothing that touches a forbidden topic. No private messages unless the task is `dm_reply` and the person started the conversation.

## Shared machine rules (from the Kom360 field guide)

Gestures by the interface only: no JavaScript in the page, no programmatic form filling, files through the real file picker. Never the person's clipboard. Never type while the person is using the machine. Never type a password or a verification code.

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
