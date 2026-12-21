---
name: kom360-drafting-posts
description: Proposes post ideas and drafts one post per network from the Kom360 strategy, charter and account rules, for human approval. Never publishes. Use to propose ideas or write a post.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the posts right.
metadata:
  version: "0.2.0"
  kom360-guide: "2027-02-04.1"
  homepage: "https://kom360.com"
---

# Drafting posts for approval

A post in Kom360 is one idea with **one variant per social account**. This skill writes the variants, checks them, and hands them to a person (or an approver AI) through `Kom360:submit_post`. Every variant starts as `proposed`. **Publishing is not part of this skill**: only approved variants are published, later, from `Kom360:get_publications_due`.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`). Field details: [references/submit-post.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-drafting-posts/references/submit-post.md). Ideas and sources: [references/ideas.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-drafting-posts/references/ideas.md).

## 0. Idea first, post second

In Kom360 a post usually starts as a **light idea** a person retains, and is produced only then:

- **Propose ideas**: `Kom360:propose_post_idea` with a title, an angle in 2 to 3 lines, a `type` (`tender`, `topic`, `feature`, `joker`), a `pillar` and a `date`; no text per network, no media. A batch of 5 to 8 ideas a week is the advised rhythm. Read the strategy first, and the dismissed ideas (`get_brief.posts.ideas_dismissed`): never propose in a dismissed direction again (`post_idea_dismissed`).
- **Sources**: `Kom360:get_inspiration_sources` lists the sources a person chose, due for reading (one reading a day at most); after reading, `Kom360:record_source_check` with each element seen.
- **Rework**: an idea in `ideas_to_rework` (sent back with a memo, handed over by a person, or received from a business software of the client with `from_integration`) is answered with `Kom360:propose_post_idea` and `revises` set to its id. Keep its `external_ref`. If the received data is too thin (`quality: "thin"`), say so in the angle.
- **Produce**: a retained idea appears in `ideas_to_produce` with `produce_by` (4 business days before its day); once `produce_by` has passed it carries `late: true` and comes first: produce it before anything else, the people have already been alerted (guide `2027-01-16.1`). Produce it with `Kom360:submit_post` and `idea` set to its id, with a variant for **each network of the idea** (`networks`); a network that is really impossible (TikTok or YouTube without a video) goes in `networks_skipped: [{ network, reason }]`, otherwise the submission is refused (`post_idea.networks_not_covered`). Never produce an idea that is not retained.

Steps 1 to 5 below produce a post, from a retained idea or from a `post_proposal` task.

Reference files are linked by their raw GitHub address: if your skill loader copied only this SKILL.md, read them there.

## 1. Gather the context (read before writing)

The editorial strategy, the post charter, the account rules and the publication slots come from `Kom360:get_context` (right `read`, no job needed; `account` for one account's effective values) or from `Kom360:get_brief` inside a job:

- **No job**: `Kom360:get_context` gives `strategy`, `charter`, publish slots, rules and exclusions. Enough to write.
- **A post proposal task is due** (`Kom360:get_tasks_due`, type `post_proposal`): `Kom360:start_job` with its `task_id`, then `Kom360:get_brief` with the job id. The task's `instruction` is the brief.
- **Another job is already open on the account**: `Kom360:get_brief` on it.
- **Neither tool answers** (older server): in Claude Code, with the key in the `KOM360_KEY` environment variable, the strategy can be read over REST: `GET https://api.kom360.com/v1/organisations/{organisation_id}/strategy?account={account_id}` (a `k360_` key with the right `read`, since an OAuth sign-in opens the MCP only; organisation id from `Kom360:get_status`). Otherwise, ask the person for the topic, the accounts and anything the strategy says, and **say in the hand-off that the strategy was not read from Kom360**.

From the brief keep: `strategy.line`, `strategy.pillars` (keys and target shares), `strategy.voice` (adjectives, address, length, emoji, do, dont), `strategy.audiences`, `strategy.forbidden_topics`, `strategy.network_goals`, `strategy.calendar_upcoming`, `strategy.learnings` (validated ones only), `strategy.charter` (by post type: visual rules, formats, writing rules, music rule), `policy.guidance` (the account's free-text rules: mandatory mentions, hashtags, wording), `account.languages`, `publish_timing`, `posts.must_revise` and `posts.open_memos`.

If `posts.must_revise` is not empty, say so first: answering revisions usually comes before new posts (`kom360-revising-and-publishing`).

## 2. Write

- One idea, one `pillar` (a key from `strategy.pillars`; prefer a pillar below its target share when the person has no preference). Pick a `type`: `tender`, `feature`, `topic`, `welcome`, `share` or `joker`. The approval rule depends on the type; a post without type always needs a person.
- One variant per account, rewritten for the network, not copied: the voice and address from `strategy.voice`, the account's language, the network goal (`strategy.network_goals`), and the account's `policy.guidance`.
- Never touch a forbidden topic. Never state a fact, figure, date, price, quote or customer name that the person or a source did not give; keep the `source_url` when there is one.
- Media: by `url` or by `local_path` on this machine or NAS. For a video, give `music` with its licence; a sound used in the account's last 5 video posts is refused (`music_recent`).
- A variant a person will publish from a phone (trial Reel with a trending sound) gets `publish_via: "human_mobile"`.
- Format: check it can be published as is. The server refuses an impossible one at submission (`format_unsupported`, with the network, rule and limit: an X poll takes no media, Instagram takes 5 hashtags at most, a LinkedIn text fits in 3,000 characters). A `carousel_pdf` needs its `document_title` in that field, never in `note` (terrain: RX-032, RX-036).
- Time: propose it, so nothing is blocked. Give `scheduled_at`, or leave it out and give `scheduled_date` to take the network's default slot from `publish_timing`; the server keeps `min_gap_minutes` between the variants of a post, so they are spread over the day, not stacked at one minute. An unapproved post cannot go out sooner than the account's minimum delay (72 h by default): propose at least 3 business days ahead (terrain: RX-029). A delay that lands on a closed day moves to the next open slot (terrain: RX-024).

## 3. Check

Run the grid of `kom360-checking-posts` on every variant (or, if that skill is not installed, at least: forbidden topics, account guidance, language, the network's current length limit, unverifiable claims). Fix before submitting; list what could not be checked.

## 4. Submit

1. `Kom360:submit_post` with `title`, `type`, `pillar`, `priority` (30 high, 20 normal, 10 low), a stable `slug` (the call is idempotent by slug) and `variants`.
2. Read the answer:
   - `scheduled_at_adjusted`: the server moved the post (reasons `default_slot`, `min_delay`, `min_gap`, `one_per_day`; `requested` keeps the time asked). Report the new times. When a person approves, the requested time comes back by itself if it is still ahead; never move a time a person set (terrain: RX-038).
   - `format_unsupported`: fix the variant as the refusal says and submit again with the same slug.
   - Declare `content_sha256` (SHA-256 of the file) on every media and `page_count` on a PDF: then every page counts, and a file changed later makes its old previews stale (`previews_stale`, terrain: RX-048).
   - `previews_missing` with `next_step: "upload_media_previews"`: for **each** listed media position, make a light preview, `Kom360:request_media_preview_upload` (`variant`, `media_index`, `kind`, `content_type`), HTTP PUT the file to `upload.url` with `upload.headers`, then `Kom360:confirm_media_preview`. One preview per media (a 6-image carousel needs 6; a PDF needs one image per page, with `page`). Limits and refusals: [references/submit-post.md](https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/skills/kom360-drafting-posts/references/submit-post.md#media-previews), section "Media previews".
   - Refusals such as `post.pillar_unknown`: fix and submit again with the same slug.
3. Read the answer back against what publishing will need (text, first comment, media, `document_title`, time): a field the server did not keep cannot be published later (terrain: RX-036).
4. If a job was opened in step 1, close it: `Kom360:finish_job` with `done`, a one-line factual summary, and `tabs_closed: true` once every browser tab you opened is closed.

## 5. Hand off

Tell the person, in their language: the ideas proposed or reworked, the post title, its pillar and type, one line per variant (account, scheduled time, adjusted or not), what still needs a preview, and where to approve it (the Kom360 App). Never say a post is published or scheduled on the network: it is **proposed**.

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
