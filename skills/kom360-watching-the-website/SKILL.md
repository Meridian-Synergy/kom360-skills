---
name: kom360-watching-the-website
description: Watches the organisation's website for Kom360. Runs Lighthouse on this machine, asks the tracked questions to AI engines, records whether the site is cited. Use for a website watch task.
license: MIT
compatibility: Needs an MCP client connected to the Kom360 MCP server (https://mcp.kom360.com), by OAuth sign-in or with an AI instance key (k360_...), with the posts right, a browser, and Lighthouse (Chrome DevTools or the lighthouse CLI).
metadata:
  version: "0.1.0"
  kom360-guide: "2027-02-02.1"
  homepage: "https://kom360.com"
---

# Watching the website

The "Website" section of Kom360 follows the organisation's websites. Kom360 itself reads every tracked page once a day (PageSpeed lab, Chrome field data, SEO and GEO checks). This skill adds what only a machine with a browser can do: a Lighthouse run on this machine, and the questions a prospect would ask to AI engines, to see whether the website is cited.

None of this is a gesture on a social network: it is allowed even for an instance in observation. It writes readings, so it stops on `billing.read_only` like any write.

Tools come from the Kom360 MCP server, written `Kom360:tool_name` (in Claude Code: `mcp__kom360__tool_name`).

## When

A `site_watch` task in `Kom360:get_tasks_due` (params: `website_id`, `engines`, `question_ids`, `lighthouse`), or a person asking for it. Open the job with `Kom360:start_job(task_id)` and close it with `Kom360:finish_job`.

## Steps

1. `Kom360:get_context`: `websites` lists each website with its tracked `pages` and its active `geo_questions` (id, text, language, engines). Keep to the task params: one website if `website_id` is set, the given engines and questions only.
2. **Lighthouse** (skip if `lighthouse` is false). For each tracked page, run Lighthouse with the mobile preset, then the desktop one. Send each run with `Kom360:record_site_audit(website, url, form_factor, scores, metrics, findings, lighthouse_version)`:
   - `scores` from 0 to 100 (Lighthouse gives 0 to 1: multiply by 100);
   - `metrics` in milliseconds: `lcp_ms`, `fcp_ms`, `tbt_ms`, `si_ms`, `ttfb_ms`, and `cls` without unit;
   - `findings`: the opportunities with an estimated saving, the biggest first, 15 at most.
   The answer gives the gap with Kom360's PageSpeed reading of the same device. A gap comes from this machine and its network: report it, do not treat it as an error. Only tracked pages are accepted (`website.page_not_found`).
3. **Citations**. For each active question and each of its engines:
   - open the engine in the browser, in a **fresh conversation**, signed out or without memory of the brand when you can;
   - ask the question **as written**, in its language;
   - read the sources the answer shows. Send `Kom360:record_geo_probe(question, engine, cited_urls, competitors_cited)`: `cited_urls` = the addresses cited as sources, as the engine shows them; `competitors_cited` = the **domains** of other businesses cited (`example.com`), never a name of a person.
   - **Never paste or summarise the answer**: Kom360 keeps only these facts and computes "cited" itself from the addresses.
   One probe per question, engine and run. An engine that asks to sign in, shows a captcha or refuses: stop asking that engine for this run, say so in the summary, and do not try to get around it.
4. **New questions** (optional). If, while asking, you see a question a prospect would plausibly ask and where the website should appear, propose it with `Kom360:propose_geo_question(website, text, language, engines, reason)`: without the brand name, in the prospects' language, with one line of reason. The owner validates or archives it; never ask a question that is not active (`geo_question.not_active`).
5. `Kom360:finish_job` with a short factual summary: pages run (with the gaps), questions asked per engine, cited or not, engines skipped and why.

## Rules

- Figures are copied from Lighthouse as they are: never round a score up, never fill a missing metric.
- A citation counts only from an address the engine shows. "The answer mentions us" without a link is not `cited`.
- The owner decides which questions are tracked. Do not propose more than a few at a time (10 at most waiting per website: `geo_question.too_many_proposed`).
- When the citation rate of a question falls to half of the 4 weeks before, Kom360 alerts the owners. Do not change what you ask to make a rate go up.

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
