---
name: kom360-checking-posts
description: Checks a draft post against the Kom360 strategy and account rules before it is submitted or revised. Use to proofread or vet a social post, or when a draft is ready.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), for the strategy and rules; works on pasted text otherwise.
metadata:
  version: "0.2.0"
  kom360-guide: "2027-01-17.1"
  homepage: "https://kom360.com"
---

# Checking a post before it goes to approval

The Kom360 server enforces caps, delays and approvals, but **it does not judge a text**: the strategy guides, the rules constrain, the writer is responsible for the content. This skill is that check. It changes nothing in Kom360: it returns a verdict and fixes; submitting stays with `kom360-drafting-posts` or `kom360-revising-and-publishing`.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`).

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## Inputs

- The draft: text, first comment, mentions, hashtags, media list, format, target account and network, planned time.
- The context, from `Kom360:get_brief` on an open job of that account: `strategy` (line, pillars, voice, audiences, forbidden topics, network goals, calendar, validated learnings, `charter`), `policy.guidance` (the account's written rules), `account.languages`, `network_note` (what is known about the network's interface). Without a job, `Kom360:get_context` with `account` gives the strategy, the charter, the publish slots and the account's rules (right `read`). Without either, use what the person gives and mark the context items as "not read from Kom360".

## The grid

Go through [references/grid.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-checking-posts/references/grid.md) for every variant. Each line gets one of: **pass**, **fix** (with the corrected wording), **ask** (only the person can decide), **not checked** (and why).

The blocking lines: forbidden topic, a fact that cannot be traced to a source, a mandatory mention missing from `policy.guidance`, wrong language, over the network's length limit, a format the network cannot publish as is (the server refuses it with `format_unsupported`). A draft with a blocking line is not ready.

## Length limits

Kom360 stores only a few format limits, the ones it refuses with `format_unsupported` (for example a LinkedIn text over 3,000 characters); the others change. Take the limit from, in order: a `format_unsupported` refusal, `network_note`, the account's `policy.guidance`, the counter shown by the network's own composer, the network's official help page. If none is available, write "length: not checked" rather than a remembered number.

## Output

```
Variant <account> (<network>, <format>): READY | NOT READY
- <grid line>: pass | fix: "<new wording>" | ask: <question> | not checked: <why>
Facts to confirm with the person: <list or none>
```

Then offer the corrected variant in full. Talk to the person in their language; keep the post in the account's language.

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
