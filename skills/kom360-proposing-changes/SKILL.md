---
name: kom360-proposing-changes
description: Turns repeated facts into Kom360 proposals (rule, strategy block, learning, task, target) with reason and evidence, for a person to accept. Never applies them. Use when a rule or strategy seems wrong.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...); rules, tasks and targets need the gestures right, strategy and learnings the posts right.
metadata:
  version: "0.2.0"
  kom360-guide: "2027-01-19.1"
  homepage: "https://kom360.com"
---

# Proposing changes, never applying them

In Kom360 the AI **proposes** and a **person decides** in the App. No tool here changes a rule, a strategy, a task or a target by itself: each creates a `proposed` item with `next_step: "human_approval"`. Propose little, and only on repeated facts.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`). Shapes of each change: [references/proposals.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-proposing-changes/references/proposals.md).

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## Choose the right tool

| The fact | Tool | Right |
|---|---|---|
| A safeguard refuses work a person then approves (same keyword, language, hour, cap) | `Kom360:propose_rule` | `gestures` |
| An account or hashtag the organisation must never touch | `Kom360:propose_rule` with `exclusion_add` | `gestures` |
| The editorial line, pillars, voice, audiences, forbidden topics, network goals, calendar or post charter no longer fit | `Kom360:propose_strategy_change` | `posts` |
| Measured posts show what works or not | `Kom360:propose_learning` | `posts` |
| Something should happen on a rhythm (engagement, replies, scouting, readings, a daily review, post proposals) | `Kom360:propose_task` | `posts` for `post_proposal`, `gestures` otherwise |
| A new account, page, group or hashtag to engage with | `Kom360:propose_target` | `gestures` |

## Steps

1. **Collect the evidence first**: the refused `reservation_ids`, the targets a person approved afterwards, the published variant ids and their readings, the learnings. In Claude Code, the REST reads of `kom360-weekly-review` help; in claude.ai, use what the tools of the day returned.
2. **Check the bar**:
   - rule: the same refusal at least three times, with a person approving afterwards (the guide's example: three targets approved by a person after a `target_not_approved` refusal on keywords);
   - learning: at least 8 published variants with a measured reading, spread over at least 14 days, otherwise the server refuses (`learning_sample_too_small`, `learning_period_too_short`). Below that, wait;
   - strategy: a reason a person can check, with evidence.
   If the bar is not met, say so and propose nothing.
3. **Write one proposal per change**, with a `reason` of one or two sentences for the person who decides, and the `evidence`.
4. **Read the answer**:
   - `created: false`: the same proposal is already pending; do not send it again.
   - `relaxes: true` (rule): the change loosens a safeguard; tell the person plainly.
   - `sensitive: true` (strategy): it removes a forbidden topic; tell the person plainly.
   - `strategy_change_dismissed` or `learning_rejected_before`: a person already said no (reason in `previous`); do not propose it again without new measurements taken after that decision.
5. **Tell the person** what was proposed, why, with which evidence, and that it waits for them in the Kom360 App. Never present a proposal as applied.

## Routines are tasks

Any recurring work (an engagement run with its gestures and daily caps, replies, scouting, readings, a daily review) belongs in a Kom360 task a person accepts, visible in the App, never in a local schedule only the machine knows. A trial phase gets a review date, so it does not last forever (terrain: RX-034, KT-019). Shapes: [references/proposals.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-proposing-changes/references/proposals.md#propose_task).

## Strategy blocks

`Kom360:propose_strategy_change` replaces **one whole block**: read the current value in `Kom360:get_brief` (`strategy`), change what is needed, send the entire block. Without `account`, it targets the organisation's strategy; with it, that account's override. The `charter` block (post charter by type) is accepted by an owner only.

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
