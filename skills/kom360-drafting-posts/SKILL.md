---
name: kom360-drafting-posts
description: Drafts one post per network from the Kom360 strategy, voice and account rules, then submits it for human approval. Never publishes. Use when asked to write or propose a post.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the posts right.
metadata:
  version: "0.1.0"
  homepage: "https://kom360.com"
---

# Drafting posts for approval

A post in Kom360 is one idea with **one variant per social account**. This skill writes the variants, checks them, and hands them to a person (or an approver AI) through `Kom360:submit_post`. Every variant starts as `proposed`. **Publishing is not part of this skill**: only approved variants are published, later, from `Kom360:get_publications_due`.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`). Field details: [references/submit-post.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-drafting-posts/references/submit-post.md).

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## 1. Gather the context (read before writing)

The editorial strategy, the account rules and the publication slots come from `Kom360:get_brief`, which needs a job:

- **A post proposal task is due** (`Kom360:get_tasks_due`, type `post_proposal`): `Kom360:start_job` with its `task_id`, then `Kom360:get_brief` with the job id. The task's `instruction` is the brief.
- **Another job is already open on the account**: `Kom360:get_brief` on it.
- **Neither**: in Claude Code, with the key in the `KOM360_KEY` environment variable, the strategy can be read over REST: `GET https://api.kom360.com/v1/organisations/{organisation_id}/strategy?account={account_id}` (a `k360_` key with the right `read`, since an OAuth sign-in opens the MCP only; organisation id from `Kom360:get_status`). Otherwise, ask the person for the topic, the accounts and anything the strategy says, and **say in the hand-off that the strategy was not read from Kom360**.

From the brief keep: `strategy.line`, `strategy.pillars` (keys and target shares), `strategy.voice` (adjectives, address, length, emoji, do, dont), `strategy.audiences`, `strategy.forbidden_topics`, `strategy.network_goals`, `strategy.calendar_upcoming`, `strategy.learnings` (validated ones only), `policy.guidance` (the account's free-text rules: mandatory mentions, hashtags, wording), `account.languages`, `publish_timing`, `posts.must_revise` and `posts.open_memos`.

If `posts.must_revise` is not empty, say so first: answering revisions usually comes before new posts (`kom360-revising-and-publishing`).

## 2. Write

- One idea, one `pillar` (a key from `strategy.pillars`; prefer a pillar below its target share when the person has no preference). Pick a `type`: `tender`, `feature`, `topic`, `welcome`, `share` or `joker`. The approval rule depends on the type; a post without type always needs a person.
- One variant per account, rewritten for the network, not copied: the voice and address from `strategy.voice`, the account's language, the network goal (`strategy.network_goals`), and the account's `policy.guidance`.
- Never touch a forbidden topic. Never state a fact, figure, date, price, quote or customer name that the person or a source did not give; keep the `source_url` when there is one.
- Media: by `url` or by `local_path` on this machine or NAS. For a video, give `music` with its licence; a sound used in the account's last 5 video posts is refused (`music_recent`).
- A variant a person will publish from a phone (trial Reel with a trending sound) gets `publish_via: "human_mobile"`.
- Time: give `scheduled_at`, or leave it out and give `scheduled_date` to take the network's default slot from `publish_timing`.

## 3. Check

Run the grid of `kom360-checking-posts` on every variant (or, if that skill is not installed, at least: forbidden topics, account guidance, language, the network's current length limit, unverifiable claims). Fix before submitting; list what could not be checked.

## 4. Submit

1. `Kom360:submit_post` with `title`, `type`, `pillar`, `priority` (30 high, 20 normal, 10 low), a stable `slug` (the call is idempotent by slug) and `variants`.
2. Read the answer:
   - `scheduled_at_adjusted`: the server moved the post (reasons `default_slot`, `min_delay`, `min_gap`, `one_per_day`). Report the new times; an unapproved post cannot be scheduled sooner than the account's minimum delay (72 h by default).
   - `previews_missing` with `next_step: "upload_media_previews"`: for **each** listed media position, make a light preview, `Kom360:request_media_preview_upload` (`variant`, `media_index`, `kind`, `content_type`), HTTP PUT the file to `upload.url` with `upload.headers`, then `Kom360:confirm_media_preview`. One preview per media (a 6-image carousel needs 6). Limits and refusals: [references/submit-post.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-drafting-posts/references/submit-post.md#media-previews), section "Media previews".
   - Refusals such as `post.pillar_unknown`: fix and submit again with the same slug.
3. If a job was opened in step 1, close it: `Kom360:finish_job` with `done` and a one-line factual summary.

## 5. Hand off

Tell the person, in their language: the post title, its pillar and type, one line per variant (account, scheduled time, adjusted or not), what still needs a preview, and where to approve it (the Kom360 App). Never say a post is published or scheduled on the network: it is **proposed**.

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
