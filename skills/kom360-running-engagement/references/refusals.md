# Kom360 refusal codes for jobs and gestures

A refusal comes back as `{ granted: false, refused: true, code, message, ... }`. It is a normal answer. `message` is translated into the connection's language; the extra fields explain it. Source: the Kom360 server catalogue (`kom360-api`, `src/i18n`), December 2026; unknown codes: read `message` and stop the gesture.

## Contents
- Stop the job
- Skip this gesture
- Wait for a person
- Fix the call

## Stop the job (close with `Kom360:finish_job`, tell the person)

| Code | Meaning |
|---|---|
| `paused_organisation`, `paused_network`, `paused_activity`, `paused_runner` | emergency stop set by a person (`pause`: reason, planned resume); a pause "even for readings" also refuses readings |
| `account_paused` | the account is paused |
| `circuit_open` | the account's circuit breaker is open (incident, or two silent failures) |
| `billing.read_only` | the space is read only for lack of a valid subscription |
| `no_policy` | rules not set for this account or gesture (`missing`): nothing happens before a person sets them |
| `outside_schedule`, `weekend_or_holiday` | outside the account's schedule |
| `runner_busy` | this instance already has a job running (`running_job_id`) |
| `runner_without_session` | no open browser session declared for the network |
| `network_phase_too_low` | the account's phase does not allow this gesture yet (phase `read`: readings and scouting only) |
| `access_mode_not_browser` | the account is not in browser mode: gestures belong to a person or the official API |
| `quota_day_total` | the daily cap for all gestures is reached |
| `maintenance` | the server is in maintenance |

## Skip this gesture (go on with the next one)

| Code | Meaning |
|---|---|
| `quota_day`, `quota_first_day` | daily cap for this gesture reached (lower on the account's first day) |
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
