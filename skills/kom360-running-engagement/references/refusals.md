# Kom360 refusal codes for jobs and gestures

A refusal comes back as `{ granted: false, refused: true, code, message, ... }`. It is a normal answer. `message` is translated into the connection's language; the extra fields explain it. Source: the Kom360 server catalogue (`kom360-api`, `src/i18n`) and its guide `2027-01-09.1`, December 2026; unknown codes: read `message` and stop the gesture.

## Contents
- Stop the job
- Skip this gesture
- Wait for a person
- Fix the call
- Incident or not

## Stop the job (close with `Kom360:finish_job`, tell the person)

| Code | Meaning |
|---|---|
| `paused_organisation`, `paused_network`, `paused_activity`, `paused_runner` | emergency stop set by a person (`pause`: reason, planned resume); a pause "even for readings" also refuses readings |
| `account_paused` | the account is paused |
| `circuit_open` | the account's circuit breaker is open (incident, or two silent failures) |
| `billing.read_only` | the space is read only for lack of a valid subscription |
| `no_policy` | rules not set for this account or gesture (`missing`): nothing happens before a person sets them |
| `outside_schedule`, `weekend_or_holiday` | outside the account's schedule |
| `runner_busy` | this instance already has a job running (`running_job_id`); a job with no sign of life for 30 minutes is closed automatically |
| `ai_quota` | the AI quota this instance reported reached the organisation's threshold: wait until `resume_at` (`next_step: "wait_until"`); finishing what was started (`record_action` of a granted token, `record_publication`, `report_incident`, `finish_job`) stays allowed |
| `observation_only` | this instance is in observation (`get_status.runner.activity_scope`): no gesture, no publication; only an owner switches it to full mode in the App |
| `runner_without_session` | no open browser session declared for the network |
| `network_phase_too_low` | the account's phase does not allow this gesture yet (phase `read`: readings and scouting only) |
| `access_mode_not_browser` | the account is not in browser mode: gestures belong to a person or the official API |
| `quota_day_total` | the daily cap for all gestures is reached |
| `maintenance` | the server is in maintenance |

## Skip this gesture (go on with the next one)

| Code | Meaning |
|---|---|
| `quota_day`, `quota_first_day` | daily cap for this gesture reached (lower on the account's first day) |
| `task_daily_cap` | the task's own daily cap for this gesture is reached (`cap`, `used`, `resets_at`): another gesture of the task, or stop |
| `quota_target_gesture`, `quota_target_week` | cap per target reached |
| `target_not_approved` | the target is not approved for this account: propose it with `Kom360:propose_target` |
| `target_excluded`, `country_or_language_excluded`, `target_erased` (erased under GDPR), `target_shadow` (observation only) | no gesture on this target |
| `target_competitor_no_like` | no like on a competitor |
| `audience_above_cap` | the target's audience is above the account's limit |
| `post_too_old` | the post is older than the maximum age for this gesture |
| `already_done` | already done or reserved on this post or target (at `start_job`: another instance has this job open) |
| `gesture_not_allowed` | this gesture is not allowed on this account |
| `duplicate_text` | the same text was used within the no-repeat window (`previous_used_at`): write a genuinely different comment or skip |
| `short_text_quota` | daily cap of very short texts reached |
| `too_soon_posts` | not enough posts by this author since the last gesture |
| `language_mismatch` | the post's language is not one of the account's languages |
| `dm_not_initiated` | private reply without `conversation_url` or `inbound_at` (the person must have written first): hand it over with `escalate_message` |
| `dm_window_closed` | Instagram or Facebook: more than 24 hours since the person's last message: hand it over |
| `dm_answer_unknown` | `answer_key` is not a validated answer of this account: hand it over |
| `dm_text_required` | a private reply needs its `text` |
| `dm_link_not_allowed` | the text holds a link that is not in the validated answer: remove it |
| `welcome_not_follower` | `criteria.welcome` on a target that is not a new follower of this account (or was there at the first reading): no welcome |
| `already_welcomed` | the welcome comment is already done: the follower is now an ordinary target, gesture without `criteria.welcome` |
| `welcome_expired` | more than 7 days since the follower was first seen, without a suitable post: given up |
| `summary_personal_data` | `escalate_message`: the summary holds an email address or a phone number: rewrite it without |

## Wait for a person

| Code | Meaning |
|---|---|
| `human_confirmation_required` | a person must confirm in the App (`reservation_id`, `confirm_before`); call again with `reservation` |
| `human_declined` | the person said no |

## Fix the call

| Code | Meaning |
|---|---|
| `key_right_missing` | the key lacks `required_right` |
| `task_not_active`, `task_not_due`, `task_other_instance` | the task cannot run now (`next_due_at`) or belongs to another instance |
| errors with `isError` (`job.not_found`, `reservation.expired`, `target.not_found`, `account.ambiguous`...) | a wrong call, not a refusal: check the ids; an expired reservation needs a new `Kom360:reserve_action` |

## Incident or not

`Kom360:report_incident` has two levels (`severity`, guide `2027-01-13.1`). **Blocking** stops only what it is about: the account's circuit breaker opens (account types), or the instance is paused, readings included (machine types), until a person lifts it. **Warning** (`non_blocking`) stops nothing: the job and the day go on. Each type has a default level; you may raise a warning to `blocking`, never lower a blocking type (refusal `severity_too_low`). The people are told by email: at once for a blocking incident, grouped every two hours for warnings.

| Situation | `report_incident`? | Level (default) | Then |
|---|---|---|---|
| Captcha, identity check | yes, `captcha` | blocking | `Kom360:finish_job` (or `Kom360:record_publication` `failed`), stop |
| Login prompt, logout | yes, `login` | blocking | same; a person signs in again |
| Locked account | yes, `account_locked` | blocking | same |
| Warning or "action blocked" from the network, comment refused or hidden | yes, `warning` | blocking | same |
| Keystrokes sent to the wrong place | yes, `input_misdirected` | blocking | same |
| The AI tool refuses to act | yes, `tool_blocked` | blocking | same |
| A window or the file dialog unavailable | yes, `ui_unavailable` | warning | carry on with what you can; raise to blocking if nothing works any more (terrain: RX-032) |
| Stopped at the time limit | yes, `timeout` | warning | the next run picks up |
| A format the network refuses | no | `Kom360:record_publication` `failed` with the reason, then a revision |
| A Kom360 refusal (cap, schedule, pause...) | no | note the code, no gesture |
| No answer from Kom360 | no | no gesture, say so in the summary |
