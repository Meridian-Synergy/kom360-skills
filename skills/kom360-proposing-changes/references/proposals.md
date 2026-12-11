# Shapes of Kom360 proposals

Source: the Kom360 MCP server and API documentation, December 2026. If the server refuses a shape, its error (`issues`) is the authority.

## Contents
- propose_rule
- propose_strategy_change
- propose_learning
- propose_task
- propose_target

## propose_rule

`{ account?, change, reason, evidence?: { reservation_ids?: [uuid], targets?: [uuid or readable_id], note? } }`. `account` is required except for `exclusion_add`.

| `change.kind` | Fields | Effect once accepted |
|---|---|---|
| `approval_keywords_add` | `keywords: [..]` | keywords added to the account's target approval rule |
| `approval_languages_add` | `languages: [..]` | languages added to that rule |
| `schedule_window_add` | `activity_type`, `window: { start, end }` | a time window added to the account's schedule |
| `daily_cap` | `gesture`, `value` | a new daily cap for one gesture |
| `exclusion_add` | `type` (`handle`, `keyword`, `country`, `language`), `value`, `network?` | an exclusion for the whole organisation (never relaxes) |

The server re-reads the evidence and computes `relaxes`.

## propose_strategy_change

`{ account?, block, value, reason, evidence?: { variants?: [uuid], learnings?: [uuid], note? } }`.

| `block` | Shape of `value` (the whole block) |
|---|---|
| `line` | one sentence |
| `pillars` | 3 to 6 `{ key, name, share, formats?, description? }`, shares adding up to 100 |
| `voice` | `{ adjectives, address: informal\|formal\|mixed, length: short\|medium\|long, emoji: none\|few\|many, do, dont }` |
| `audiences` | list of short personas |
| `forbidden_topics` | `[{ topic, note? }]` |
| `network_goals` | `[{ network, intent, indicator }]`, indicator in followers, reach, views, reactions, comments, shares, clicks, profile_views |
| `calendar` | `[{ title, start, end?, yearly?, pillar?, note? }]` |

## propose_learning

`{ account?, statement, claim?: { metric, pillar?, network?, direction: higher\|lower }, evidence: { variants: [uuid] (1 to 200), audience_snapshots?: [uuid], note? } }`. `metric` in views, reactions, comments, shares, clicks, engagement. At least 8 measured variants over at least 14 days. A validated learning is reviewed after 90 days, or earlier when new measures contradict it.

## propose_task

`{ type, account?, title?, instruction?, rrule? or due_at?, timezone?, starts_at?, time_window?, params?, runner_id?, note? }`. Types: `engagement`, `scouting`, `audience_reading`, `post_metrics_reading` (these four need an account), `post_proposal`, `daily_review`, `custom` (needs an `instruction`). Recurring example: `rrule: "FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0"`. Always created `proposed`.

## propose_target

`{ network, handle, url?, family?, category?, audience?, country?, language?, reason?, account? }`. Networks: instagram, linkedin, tiktok, youtube, x, facebook_page, facebook_group, reddit. Report the `readable_id` the server returns. Refused when the target matches an exclusion.
