# Cases, gestures and alerts

Inputs, decisions and refusals of the four community tools of the Kom360 MCP server (guide `2027-02-02.1`). Examples use fictitious data.

## Contents
- submit_community_case
- Decisions by kind
- reserve_community_action and record_community_action
- raise_community_alert
- Refusals

## submit_community_case

`{ account, kind, external_ref, url, subject_handle?, summary, evidence?, proposed_decision, reason, rule_keys?, confidence, doubts?, job? }`

| Field | Limit |
|---|---|
| `external_ref` | 500 characters; the same object is updated while it is proposed |
| `url` | 1 000 characters |
| `subject_handle` | 200 characters; erased 30 days after the case closes |
| `summary` | 1 to 500 characters, no email address or phone number |
| `evidence.answers` | 10 answers of 500 characters at most, in the rulebook order |
| `evidence.excerpt` | 300 characters |
| `evidence.signals` | 10 short signals |
| `reason` | 1 to 300 characters |
| `rule_keys` | 10 keys of `rulebook.rules` at most |
| `doubts` | 5 lines of 200 characters at most |

Answer: `{ case, created, auto_decision, next_step }`. `auto_decision` is `{ status: "applied" }` or `{ status: "not_applied", reason }` with `requires_advanced`, `not_permitted`, `doubt`, `open_alert` or `sanction`.

Example:

```json
{
  "account": "groupe-exemple",
  "kind": "join_request",
  "external_ref": "https://example.org/groups/exemple/requests/1001",
  "url": "https://example.org/groups/exemple/requests/1001",
  "subject_handle": "membre.exemple",
  "summary": "Asks to join, answered the three entry questions, flies a small drone for roof surveys.",
  "evidence": { "answers": ["Yes", "Roof surveys", "I accept the rules"], "signals": [] },
  "proposed_decision": "accept",
  "reason": "Answers match accept_when: a drone pilot who accepts the rules.",
  "confidence": "clear"
}
```

## Decisions by kind

| `kind` | Decisions | Gesture |
|---|---|---|
| `join_request` | `accept`, `refuse`, `no_action` | `accept_member`, `refuse_member` |
| `pending_post` | `approve_post`, `reject_post`, `no_action` | `approve_post`, `reject_post` |
| `report`, `rule_breach` | `remove_content`, `mute_member`, `ban_member`, `no_action` | the same names |

`remove_content`, `mute_member` and `ban_member` are sanctions: only a person decides them. `no_action` closes the case without a gesture.

The rulebook decides alone (`advanced` level only) a case whose proposed decision is in `auto_decisions` (`accept_join`, `refuse_join`, `approve_post`, `reject_post`), with `confidence: clear`, no `doubts`, no open alert on its link or member, and never a sanction.

## reserve_community_action and record_community_action

`Kom360:reserve_community_action(job, case, gesture)`: a decided case and the gesture of its decision. Answer `{ granted, token, expires_at, gesture, case, resumed, next_step }`; the token lasts 30 minutes, the same call replayed gives the same token.

Daily caps per account (a reserved gesture counts): admissions and refusals 100, posts 50, removals 20, mutes and bans 10.

`Kom360:record_community_action(token, status, note?)`: `done` (the case is `executed`), `failed` (the case is `failed`, a person decides again), `skipped` (it stays `decided`). Replayable with the same token.

## raise_community_alert

`{ account, url, case?, subject_handle?, motive, trigger_key?, urgency, summary, advice?, job? }`

| `motive` | When |
|---|---|
| `conflict` | members in an escalating conflict |
| `expert_question` | a question that needs an expert, legal or commercial answer |
| `press_legal` | press, lawyer, threat of legal action |
| `personal_data` | personal data exposed in the community |
| `minor` | a member who may be a minor |
| `spam_raid` | spam in numbers, a raid |
| `sensitive_topic` | a sensitive topic of the strategy; `trigger_key`: the topic |
| `rulebook_trigger` | a trigger of the rulebook; `trigger_key`: its key |
| `other` | anything a person should see before anyone acts |

`urgency`: `urgent` (bell and e-mail at once) or `watch` (bell and daily summary). `summary` 1 to 300 characters, `advice` 300 at most, both without an email address or a phone number. Answer `{ alert { id, status, urgency, created }, notified, next_step: "do_not_act" }`.

## Refusals

| Code | Meaning, what to do |
|---|---|
| `account_not_community` | the account is not a community: no moderation job here |
| `community_kind_decision_mismatch` | the decision is not allowed for this kind (`allowed` lists them) |
| `community_rule_unknown` | a key of `rule_keys` is not in the rulebook (`unknown`) |
| `community_trigger_unknown` | `trigger_key` is not a trigger of the rulebook or a sensitive topic |
| `community_case_final` | a person already decided this case, or it is closed: do not rewrite it |
| `community_case_not_decided` | nothing to execute yet: wait for a person |
| `community_gesture_mismatch` | the gesture is not the one of the decision |
| `community_level_watch` | watch level: a person acts, never you |
| `community_level_not_allowed` | this level is not allowed on this network |
| `community_alert_open` | an alert is open on the link or the member: no gesture |
| `community_daily_cap` | the cap of this family of gestures is reached for today (`cap`) |
| `summary_personal_data` | an email address or a phone number in a text: rewrite without it |
| `observation_only` | an instance in observation can record cases and alerts, not reserve or record gestures |

The refusals of every gesture apply too: `maintenance`, emergency pauses, `account_paused`, `circuit_open`, `access_mode_not_browser`, `already_done` (another instance holds the gesture).
