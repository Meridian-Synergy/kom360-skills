# Kom360 REST reads for a review

Base: `https://api.kom360.com/v1/organisations/{organisation_id}` (id from `Kom360:get_status`). Auth: `Authorization: Bearer $KOM360_KEY`, key right `read`. Lists take `limit` (50 by default, 500 at most) and `offset` and return `total`. Dates are ISO 8601. The live contract is `https://api.kom360.com/openapi.json`: if a field below differs, the contract wins. Source: Kom360 API documentation, December 2026.

## Contents
- Example call
- Statistics
- Journal
- Strategy

## Example call

```
curl -sS -H "Authorization: Bearer $KOM360_KEY" -H "Accept-Language: en" \
  "https://api.kom360.com/v1/organisations/$ORG/stats/gestures-audience?from=2026-12-07&to=2026-12-14&interval=week"
```

Read-only GET calls only. Writes (`POST`, `PUT`, `PATCH`, `DELETE`) are out of scope for this skill.

## Statistics

| Route | What it gives |
|---|---|
| `GET …/stats/gestures-audience?from=&to=&account=&interval=day\|week` | per account and period: gestures done by type and total, followers at start and end and gained (`null` when not measured), feedback (replies given, posts published, posts measured, reactions, comments) |
| `GET …/stats/accounts/{accountId}?from=&to=` | one point per local day (followers, following, posts, profile views, reach, status) and `followers.change_7d`, `change_30d` |
| `GET …/stats/posts?from=&to=&account=&network=&sort=views\|reactions\|comments\|shares\|clicks\|engagement` | published variants of the period with their latest reading, ranked; `engagement` = reactions + comments + shares; unmeasured ones last with `rank: null` |
| `GET …/stats/posts/{postId}` | one post, day 1 to day 30 series per variant |
| `GET …/stats/pillars?account=` | last 30 days: each pillar's target share against its actual share, plus unassigned |
| `GET …/post-metrics?variant=&post=&account=&from=&to=` | raw post readings, newest first |

## Journal

| Route | What it gives |
|---|---|
| `GET …/jobs?account=&type=&status=&from=&to=` | jobs with `status` (`planned`, `running`, `done`, `skipped`, `missed`, `failed`) and `summary` |
| `GET …/actions?account=&gesture=&status=&origin=&from=&to=` | gestures with `status` (`done`, `skipped`, `failed`, `failed_silent`), `origin` (`agent` or `human`), `evidence` |

## Strategy

| Route | What it gives |
|---|---|
| `GET …/strategy?account=` | effective strategy (organisation, account override) |
| `GET …/strategy/learnings?status=&account=` | learnings and their status (`proposed`, `validated`, `to_review`, `rejected`) |
| `GET …/strategy/proposals?status=&account=` | strategy change proposals and their status |
