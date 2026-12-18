---
name: kom360-moderating-a-community
description: Runs a Kom360 moderation job on a community the organisation administers. Records cases, alerts a person when in doubt, executes only decided cases. Use for a moderation task.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the gestures right, and a browser signed in as an admin of the community.
metadata:
  version: "0.1.0"
  kom360-guide: "2027-02-02.1"
  homepage: "https://kom360.com"
---

# Moderating a community

A **community** in Kom360 is a social account of a group the organisation **administers**: a Facebook group, a subreddit, a Discord server, a Telegram group, a Slack workspace. `Kom360:get_context` shows it with `accounts[].community_level` (`null`: an ordinary account).

In a moderation job you **look and propose**; a person decides; you execute only what was decided. When something is delicate, you **do nothing and alert a person**.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`). Exact inputs, decisions and refusals: [references/cases-and-alerts.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-moderating-a-community/references/cases-and-alerts.md).

## The three levels

| Level | What you do |
|---|---|
| `watch` | Read, record cases, alert. **Never act** on the platform: a person decides and does it by hand. Reddit is always at this level. |
| `assisted` | Record cases with a proposed decision; a person decides; you execute the decided cases. |
| `advanced` | Same, and the rulebook decides alone a **clear** case it permits (`next_step: execute_now`). Never a sanction. |

Sanctions (`remove_content`, `mute_member`, `ban_member`) are **always** decided by a person, at every level.

## When

A `moderation` task in `Kom360:get_tasks_due`, or `get_tasks_due.community_cases_to_execute` above zero (cases a person decided, waiting for you). Open the job with `Kom360:start_job` (the task id, or `type: "moderation"` and the account) and close it with `Kom360:finish_job`.

## Steps

1. `Kom360:get_brief`: `community` gives `level`, `rulebook` (entry questions, `accept_when`, `refuse_when`, `rules` with their keys, `alert_triggers`, `guidance`), `auto_decisions`, `cases_to_execute`, `cases_proposed`, `open_alerts`, `daily_caps` and `sensitive_topics`. Read the rulebook before looking at anything.
2. **Decided cases first** (not at `watch`). For each case of `cases_to_execute`, one at a time:
   - `Kom360:reserve_community_action(job, case, gesture)` with the gesture of its decision (`accept` → `accept_member`, `refuse` → `refuse_member`, `approve_post`, `reject_post`, `remove_content`, `mute_member`, `ban_member`);
   - only with a granted token, make that one gesture on the platform;
   - `Kom360:record_community_action(token, status, note)`: `done` when it is done, `failed` when you tried and it did not work (a person decides again), `skipped` when you did not try (the case stays decided).
   A refusal stops that case: `community_alert_open` (an alert is open on its link or member: leave it), `community_level_watch`, `community_daily_cap` (stop that family of gestures for today), `community_case_not_decided`.
3. **Look at what waits** in the admin area of the community: join requests, posts waiting for an admin, reports from members, and anything you see that breaks a rule.
4. **Record each one** with `Kom360:submit_community_case`:
   - `kind` (`join_request`, `pending_post`, `report`, `rule_breach`), a stable `external_ref` (the id or address on the platform: the same object is updated, never doubled), a `url` a person can open, `subject_handle` if a member is concerned;
   - `summary` in your own words, without an email address or a phone number, never the copied message;
   - `evidence`: for a join request the `answers` to the entry questions in the rulebook order, otherwise a short `excerpt`, and `signals` (`no_answers`, `new_account`, `link_only`, `off_topic`, `duplicate`);
   - `proposed_decision`, a one-line `reason` a person judges at a glance, the `rule_keys` involved;
   - `confidence: clear` only when the rulebook settles it; otherwise `doubt` with `doubts` (what a person should look at).
   `next_step: execute_now` (decided by the rulebook, `advanced` only): execute it as in step 2. `wait_for_person`: leave it.
5. **In doubt, do nothing and alert**: `Kom360:raise_community_alert(account, url, motive, urgency, summary, advice)`, with `case` or `subject_handle` when it concerns a case or a member. See [When to alert](#when-to-alert).
6. `Kom360:finish_job` with a short summary: cases recorded (by kind and proposed decision), cases executed, alerts raised, what was refused and why.

## When to alert

Alert instead of acting (or proposing a sanction) for:
- a conflict between members that is escalating (`conflict`);
- a question that needs an expert, a legal or a commercial answer (`expert_question`), the press, a lawyer, a threat of legal action (`press_legal`);
- personal data exposed (`personal_data`), a member who may be a minor (`minor`);
- spam in numbers or a raid (`spam_raid`);
- a sensitive topic of the strategy (`sensitive_topic`, `trigger_key`: the topic from `community.sensitive_topics`) or a trigger of the rulebook (`rulebook_trigger`, `trigger_key`: its key);
- anything else that a person should see before anyone acts (`other`).

`urgent` tells a person at once (bell and e-mail); `watch` goes to the bell and the daily summary. Use `urgent` only when waiting until tomorrow could hurt someone or the community. One open alert per link: raising it again updates it, the urgency only goes up. `advice` says what you would do; you never do it yourself. While an alert is open on a link or a member, no gesture on their cases.

## Rules

- **Never act at the `watch` level**, and never on Reddit: record and alert only.
- **Never a sanction** without a person's decision. Never stretch `confidence: clear` to let the rulebook decide.
- **One gesture at a time, at a human pace**: pause between gestures, never in bursts. Stay well under the daily caps.
- **First warning from the platform** (captcha, "you are going too fast", login prompt, restriction): `Kom360:report_incident`, then `Kom360:finish_job`, then stop.
- Leave the platform's own admin tools as they are (for example Admin Assist on a Facebook group): do not change their settings.
- Never write to a member in private, never post in the community on behalf of the organisation in this job.
- Summaries, reasons, advice and notes: in your words, without an email address or a phone number (`summary_personal_data`).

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
