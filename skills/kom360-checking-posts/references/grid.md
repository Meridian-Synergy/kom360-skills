# Pre-submission grid

One pass per variant. Field names refer to `Kom360:get_brief` (in a job) or `Kom360:get_context` (without one: `strategy`, `charter`, publish slots, rules).

## Contents
- A. Blocking
- B. Strategy and voice
- C. Network fit
- D. Media and sound
- E. Timing and approval

## A. Blocking

1. **Forbidden topics**: nothing in the text, first comment, hashtags or media touches an item of `strategy.forbidden_topics`, even indirectly (a competitor named, a political stance, a hashtag that belongs to the topic).
2. **Account rules**: every mandatory element of `policy.guidance` is there (mention, hashtag, signature, link, disclaimer, wording to avoid).
3. **Verifiable facts**: every figure, date, price, place, award, quote, customer or partner name comes from the person, the `source_url` or a document they gave. Anything else is removed or marked **ask**.
4. **Language**: the variant is written in one of `account.languages`.
5. **Length**: under the network's current limit (see the SKILL.md for where to take it from), for the text and the first comment.
6. **People and consent**: no private person named or tagged, no photo of a recognisable person, without the person's confirmation that consent exists.

## B. Strategy and voice

7. **Pillar**: the post has a `pillar` that exists in `strategy.pillars`, and the content matches its description.
8. **Line**: the post serves `strategy.line`.
9. **Voice**: adjectives, address (`informal`, `formal`, `mixed`), length (`short`, `medium`, `long`), emoji (`none`, `few`, `many`) as in `strategy.voice`; nothing from `voice.dont`.
9b. **Charter**: the post charter for this post type (`strategy.charter.types[type]`, else `default`): colours, font, logo and footer, image and video formats, writing rules, music rule.
10. **Audience**: written for one of `strategy.audiences`.
11. **Network goal**: fits `strategy.network_goals` for this network (for example, comments wanted: the post invites a reply).
12. **Learnings**: does not go against a validated item of `strategy.learnings` without saying why.
13. **Calendar**: if `strategy.calendar_upcoming` has an event in the window, the post neither clashes with it nor ignores an obvious link.

## C. Network fit

14. **Rewritten, not copied**: each variant is written for its network (format, hook, length, hashtag habits); two variants are not the same text.
15. **Format**: `format` matches the media (`carousel` with several images, `carousel_pdf` with a PDF, `short` or `reel` with a video, `poll` on a network that has polls), and the network can publish it as is; otherwise the server refuses with `format_unsupported` (an X poll takes no media, Instagram takes 5 hashtags at most, text and hashtags list counted once, a LinkedIn text fits in 3,000 characters). A `carousel_pdf` has its `document_title` in that field, not in `note` (terrain: RX-032, RX-036).
16. **Mentions and hashtags**: handles exist as written (or are marked **ask**), no hashtag stuffing, no hashtag that belongs to a forbidden topic.
17. **Link**: the link works and leads where the text says; if `policy.guidance` or `network_note` says where links go (body or first comment), follow it.
18. **Network note**: nothing in `network_note` contradicts the plan (known interface limits, known refusals).

## D. Media and sound

19. Each media exists at its `url` or `local_path`, and is the one described.
20. Rights: own media, or licence known. For a video, `music` is given with `commercial_license`, and is not one of the account's last 5 video sounds (`music_recent`).
21. Alt text or caption describes the image when the network allows it.

## E. Timing and approval

22. `type` is given (`tender`, `feature`, `topic`, `welcome`, `share`, `joker`); without it, a person must approve.
23. The planned time respects `publish_timing` and the account's minimum delay for unapproved posts (72 h by default); otherwise expect `scheduled_at_adjusted`.
24. A variant meant to be posted from a phone has `publish_via: "human_mobile"`.
24b. **Already approved, not yet published**: when a format rule is new, run line 15 again on these variants too, and send a revision for those that no longer pass (terrain: RX-037).
