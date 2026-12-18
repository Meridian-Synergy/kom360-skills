# Shapes of Kom360 proposals

Source: the Kom360 MCP server and API documentation, guide `2027-01-13.1`, December 2026. If the server refuses a shape, its error (`issues`) is the authority.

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
| `charter` | the post charter: colours, font, logo and footer, image and video formats, writing rules, music rule, by post type (`types[type]`, `default`); read the current value in `get_context.charter` and send it whole. Only an owner accepts it |

## propose_learning

`{ account?, statement, claim?: { metric, pillar?, network?, direction: higher\|lower }, evidence: { variants: [uuid] (1 to 200), audience_snapshots?: [uuid], note? } }`. `metric` in views, reactions, comments, shares, clicks, engagement. At least 8 measured variants over at least 14 days. A validated learning is reviewed after 90 days, or earlier when new measures contradict it.

## propose_task

`{ type, account?, title?, instruction?, rrule? or due_at?, timezone?, starts_at?, time_window?, params?, runner_id?, note? }`. Types: `engagement`, `scouting`, `audience_reading`, `post_metrics_reading`, `replies` (these five need an account), `post_proposal`, `daily_review`, `custom` (needs an `instruction`). Recurring example: `rrule: "FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0"`. Always created `proposed`.

`params` by type (an unknown field is refused):

| Type | `params` |
|---|---|
| `engagement` | `gestures` (the gestures aimed at), `daily_caps` (`{ gesture: 1 to 500 }`, the task's cap per local day of the account, gestures from `gestures`), `per_day` (`{ min, max }`, 1 to 12 runs a day in the time window) |
| `scouting` | `query`, `max_targets` (1 to 100), `per_day` |
| `replies` | `per_day` |
| `post_metrics_reading` | `variant_id` and `day_offset` (D+N), both required |
| `post_proposal` | `topic`, `count` (1 to 20) |
| `audience_reading`, `daily_review`, `custom` | none |

With `per_day`, Kom360 decides each day's occurrences in the window; `get_tasks_due` gives them one by one.

## propose_target

`{ network, handle, url?, family?, category?, audience?, country?, language?, keywords?, kind?, reason?, account? }`. Networks: instagram, linkedin, tiktok, youtube, x, facebook_page, facebook_group, reddit, threads, bluesky, pinterest, google_business_profile, mastodon, telegram, discord, slack. Give what you checked: `language`, `audience` (followers), `keywords` (its themes, hashtags included) and `kind` (professional, institution, media, vendor, competitor, other). The server applies the account's approval rule at once: an obvious target passes on its own (autonomous mode), the others wait for a person with the reason of the doubt (`links[].doubts`: small account, theme, language, institution, media, vendor). Never stretch a criterion to make a target pass. Report the `readable_id` the server returns. Refused when the target matches an exclusion.
