---
name: kom360-revising-and-publishing
description: Answers Kom360 revision memos, then publishes only the variants Kom360 lists as due and logs each result. Use when posts were sent back for changes or when publications are due.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the posts right, and a browser session for publishing.
metadata:
  version: "0.1.0"
  homepage: "https://kom360.com"
---

# Revising and publishing

After `Kom360:submit_post`, an arbiter (a person, or an approver AI) approves, requests changes with a memo, or rejects. This skill handles what comes back: revisions first, then publications. **It publishes only what `Kom360:get_publications_due` lists in `due`**, and nothing else.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`).

## Part 1: revisions

1. `Kom360:get_revision_requests` (optionally for one `account`): variants with status `changes_requested` and open memos, with the current content and the memo text, highest priority first.
2. For each memo, change what the memo asks and only that. Re-read the strategy and account rules (`Kom360:get_brief` on an open job) when the memo is about tone, facts or rules. If `kom360-checking-posts` is installed, run its grid on the new version.
3. `Kom360:submit_post_revision` with `variant`, the changed fields only (fields left out keep their value), `memo` (the memo id) and a short `reply` for the arbiter. The variant goes back to arbitration as `revised`.
4. If a media changed, upload its preview again (`Kom360:request_media_preview_upload`, HTTP PUT, `Kom360:confirm_media_preview`) for each position in `previews_missing`.
5. A **rejected** variant is final: do not argue it, do not resubmit it as a new post.

## Part 2: publications

1. `Kom360:get_publications_due`. Publish only the `due` list. Each item says whether a person approved it (`approved_by_person`, `approved_at`); if the person asked for "approved by a person only", skip the others and say so. Items in `waiting` (`approval_required`, `alert_not_sent`) or `blocked` (`account_paused`, `circuit_open`, `network_phase_too_low`, `access_mode_not_browser`) are not published.
2. For each due variant, in the browser, by the interface only: publish exactly the approved text, media and first comment, once. One click on the publish button, never a second try.
3. Do the account's after-publication `checklist` returned with the item (for example, post the first comment), and keep the evidence (URL, URN).
4. `Kom360:record_publication`:
   - `published` with the public `url`, the real `published_at`, and the `checklist` items marked done with their evidence;
   - `failed` with a factual `detail` (and `Kom360:report_incident` with `publish_failed` if the network blocked it);
   - `scheduled` with `scheduled_at` if the approved variant was programmed with the network's own scheduler.
5. A variant with `publish_via: "human_mobile"` never appears here and `record_publication` refuses it (`human_mobile_only`): a person publishes it from a phone.

## Hand-off

Tell the person, in their language: revisions answered (variant, memo, what changed), publications done with their links, failures with their detail, and what was left waiting and why.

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
