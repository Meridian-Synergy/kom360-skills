---
name: kom360-revising-and-publishing
description: Answers Kom360 revision memos, publishes only the variants Kom360 lists as due, logs each result, and pins the planned post. Use when posts were sent back for changes or when publications are due.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the posts right, and a browser session for publishing.
metadata:
  version: "0.2.0"
  kom360-guide: "2027-02-04.1"
  homepage: "https://kom360.com"
---

# Revising and publishing

After `Kom360:submit_post`, an arbiter (a person, or an approver AI) approves, requests changes with a memo, or rejects. This skill handles what comes back: revisions first, then publications. **It publishes only what `Kom360:get_publications_due` lists in `due`**, and nothing else.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`).

## Part 1: revisions

1. `Kom360:get_revision_requests` (optionally for one `account`): variants with status `changes_requested` and open memos, with the current content and the memo text, highest priority first.
2. For each memo, change what the memo asks and only that. Re-read the strategy and account rules (`Kom360:get_brief` on an open job) when the memo is about tone, facts or rules. If `kom360-checking-posts` is installed, run its grid on the new version.
3. `Kom360:submit_post_revision` with `variant`, the changed fields only (fields left out keep their value), `memo` (the memo id) and a short `reply` for the arbiter. The variant goes back to arbitration as `revised`. A format the network cannot publish is refused here too (`format_unsupported`): fix it as the refusal says.
4. Give every media its `content_sha256` (SHA-256 of the file, for instance `sha256sum carousel.pdf`) and, for a PDF, its `page_count`, even when you did not touch it. If the content changed (even a file fixed at the same path), every preview of that media becomes stale: upload **all** of them again (`Kom360:request_media_preview_upload`, HTTP PUT, `Kom360:confirm_media_preview`), for each item of `previews_stale` and each position or page in `previews_missing` (`missing_pages`), not only the pages you think changed (terrain: RX-048). `Kom360:confirm_media_preview` tells you what is left (`variant_previews_stale`, `variant_missing_pages`). A person can approve a variant with a stale preview only by confirming it.
5. A **rejected** variant is final: do not argue it, do not resubmit it as a new post.
6. A variant whose publication is uncertain (`publication_uncertain`) is not revised until a person confirms it is not online.
7. An idea sent back for another angle is not a post revision: answer it with `Kom360:propose_post_idea` and `revises` (see `kom360-drafting-posts`).
8. A memo without a variant is for the **whole post**. Kind `change_request`: its variants come back for changes, revise each as above. Kind `note` (for instance "this post on every active network"): no status changes, do only what it asks and answer with `Kom360:submit_post(slug, memo, reply)`, adding variants if it asks for them (see `kom360-drafting-posts`); the reply closes it.

## Part 2: publications

0. At the start of the run, if your host really shows your usage level, `Kom360:report_ai_quota`. An answer with `next_step: "wait_until"` brings nothing new until `resume_at`; a refusal `observation_only` means this instance does not publish (only an owner changes that in the App).
1. `Kom360:get_publications_due`. Publish only the `due` list. Each item says whether a person approved it (`approved_by_person`, `approved_at`); if the person asked for "approved by a person only", skip the others and say so. An item with `outside_publish_schedule: true` is due all the same. Items in `waiting` (`approval_required`, `alert_not_sent`, `time_set_by_person`: a person chose the time, it never goes out without an approval) or `blocked` (`account_paused`, `circuit_open`, `network_phase_too_low`, `access_mode_not_browser`) are not published.
2. For each due variant, call `Kom360:get_publications_due` again right before publishing: if it is no longer `due`, do not publish it. Check the format can be published as is; if not, see step 4 `failed`, never something close (terrain: RX-032, RX-037).
3. In the browser, by the interface only: publish **exactly** the approved text, media, mentions and first comment (not a word changed, no emoji added). Check the network shows every media before clicking (terrain: RX-041). One click on the publish button, never a second try. Read the result: the post is visible on the profile; take its public link from the page or the tab's address, never through the clipboard (G2).
4. Do the account's after-publication `checklist` returned with the item (for example, post the first comment), and keep the evidence (URL, URN). Close end-of-publication dialogs by their own button; never "Boost", "Promote" or a purchase.
5. `Kom360:record_publication`, every time, failures included:
   - `published` with the public `url`, the real `published_at`, and the `checklist` items marked done with their evidence;
   - `failed` with a factual `detail` and `clicked`: was the network's publish button clicked? When in doubt, `clicked: true`. A failure after the click means the post may be online: the variant is blocked (`publication_uncertain`, `next_step: "wait_for_person_check"`) and nobody retries it, neither you nor a person, until a person confirms in Kom360 that it is not online;
   - a format the network refused: `failed` with `clicked: false` and the reason, then `Kom360:submit_post_revision` with that reason; a person approves again. It is not an incident (terrain: RX-032). `Kom360:report_incident` is for a network that blocked the account (`publish_failed`, captcha, login, warning);
   - `scheduled` with `scheduled_at` if the approved variant was programmed with the network's own scheduler.
6. A due item with `pin_after_publish: true` is the post the owner chose to pin on the profile: once it is published and recorded, pin it (see Part 3).
7. A variant with `publish_via: "human_mobile"` never appears here and `record_publication` refuses it (`human_mobile_only`): a person publishes it from a phone.

## Part 3: the pinned post

The owner chooses the pinned post of each account in the Kom360 App; without a choice, it is the published post with the most likes (reading at day 7, else the latest), kept 30 days. You never pick another one yourself: the review every 30 days is the owner's.

1. `Kom360:get_tasks_due` lists `pinned_to_apply` (the planned post is published and was not seen pinned at the last reading) and `pinned_to_review` (just tell the person: the owner decides in the App).
2. Right before pinning: `Kom360:pin_post` with `account`, `gesture: "pin"` and the `variant`. Removing another pinned post to make room: `gesture: "unpin"` with its `url`. Refusals are final: `gesture_not_supported_on_network` (pinning is only allowed where its limit is verified on an official source: X today, 1 post, pinning another replaces it), `network_phase_too_low`, pin_not_planned (not the planned post, or not published yet: pin it right after its publication), `unpin_planned_post`.
3. In the browser, by the interface only: one click on the network's pin action of that post, then read the profile.
4. `Kom360:record_audience` with `pinned: [{ url }]`: the posts you now see pinned. Report them at every audience reading too, even on a network where Kom360 refuses pinning: that is the field check that may open it later.

## After an approval

A person's approval brings back the time that was asked (`requested`) when the minimum delay had pushed it and it is still ahead. Read the scheduled times again after an approval and tell the person if one differs from what they chose (terrain: RX-038). At the end of the run, close every browser tab you opened (terrain: RX-035).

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
