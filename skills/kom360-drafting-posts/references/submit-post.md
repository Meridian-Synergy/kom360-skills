# `Kom360:submit_post`: fields and media previews

Source: the Kom360 MCP server (`kom360-api`, `src/mcp/tools.ts` and `src/services/posts.ts`) and its guide `2027-01-13.1`, December 2026. The server is the authority: if a field here is refused, trust the error message and the latest `Kom360:get_onboarding`.

## Contents
- Post fields
- Variant fields
- Answer
- Media previews

## Post fields

| Field | Values |
|---|---|
| `title` | 1 to 200 characters (internal, for the approver) |
| `slug` | optional, `^[a-z0-9][a-z0-9-]{0,79}$`; the call is idempotent by slug |
| `type` | `tender`, `feature`, `topic`, `welcome`, `share`, `joker` (decides the approval rule) |
| `pillar` | key of a pillar of `get_brief.strategy.pillars`; unknown key: `post.pillar_unknown` |
| `priority` | 1 to 100: 30 high, 20 normal (default), 10 low |
| `source_url`, `entry_url` | optional URLs (where the idea comes from, where the post leads) |
| `variants` | 1 to 20 variants, one per account |
| `idea` | optional, id of the retained idea this post produces (from `ideas_to_produce`); refused with `post_idea.not_retained` or `post_idea.already_produced`. The post needs a variant for each network of the idea, or the network in `networks_skipped` (`post_idea.networks_not_covered`, with `missing`) |
| `networks_skipped` | optional, `[{ network, reason }]`: networks really impossible for this post; the person sees the reason. Also for a post without an idea and for an addition |

## Variant fields

| Field | Values |
|---|---|
| `account` | social account id (uuid) or handle |
| `format` | `carousel_pdf`, `carousel`, `short`, `reel`, `poll`, `image`, `text` |
| `text` | up to 10,000 characters (the network's own limit is usually lower: check it) |
| `first_comment` | up to 5,000 characters |
| `mentions`, `hashtags` | up to 50 each |
| `media` | up to 20 items `{ url? , local_path?, type, order?, content_sha256?, page_count? }`, `type` in `image`, `video`, `pdf`, `gif`, `audio`, `link`; `url` or `local_path` required; `content_sha256`: SHA-256 of the file (64 hex); `page_count`: PDF only, 1 to 20 |
| `music` | `{ title, author?, library?, commercial_license }` for a video |
| `scheduled_at` | ISO date-time with offset |
| `scheduled_date` | `YYYY-MM-DD`, used when `scheduled_at` is absent: the network's default slot that day |
| `publish_via` | `agent` (default) or `human_mobile` |
| `document_title` | title of the document of a `carousel_pdf`, up to 200 characters; required on LinkedIn (refusal `format_unsupported`, rule `linkedin.document_title`). Never put it in `note` |
| `note` | up to 2,000 characters: why this version changed, or instructions for publishing; given back to the publishing agent |

## Answer

- Every variant starts as `proposed`.
- `scheduled_at_adjusted`: one item per moved variant, `{ variant_id, requested, scheduled_at, reasons }`, reasons in `default_slot`, `min_delay`, `min_gap`, `one_per_day`. `requested` keeps the time asked (the default slot of `scheduled_date` when no time was given). The whole post moves by the same gap, keeping the spacing between variants. When a person approves, the requested time comes back if it is still ahead.
- Refusal `format_unsupported` (also at `submit_post_revision`): the network cannot publish this format, with `network`, `rule`, `value`, `limit` and `source`. Examples from the guide: an X poll takes no media, Instagram takes 5 hashtags at most (text and hashtags list, each counted once), a LinkedIn text fits in 3,000 characters. Fix and submit again.
- `previews_missing` and `next_step: "upload_media_previews"` while a media has no preview; with `page_count`, each entry also lists `missing_pages` (`{ media_index, page }`, pages with no preview at all).
- `previews_stale` (`{ variant, media_index, kind, page }`): previews made for a previous content of the media (its `content_sha256` changed). Upload them again; `next_step` stays `upload_media_previews` until none is left.

## Media previews

The original stays on the machine or NAS; the reviewer sees a light preview.

1. `Kom360:request_media_preview_upload` with `variant`, `media_index` (0 for the first media), `kind`, `content_type` and, for a PDF, `page` (1 to 20).
2. HTTP PUT the file to `upload.url` with `upload.headers` (link valid 2 hours).
3. `Kom360:confirm_media_preview` with `preview`. The answer lists `variant_previews_missing`, `variant_missing_pages` and `variant_previews_stale`: what is still to upload.

Content fingerprint (terrain: RX-048): give each media `content_sha256` (the SHA-256 of the file, `sha256sum file`) and, for a PDF, `page_count` (1 to 20), at `submit_post` and at every `submit_post_revision`. When the content changes, even at the same path, **every** preview of that media becomes stale: upload them all again. A person can approve a variant with a stale preview or a missing page only by confirming it.

| Kind | Rules |
|---|---|
| `image` (still media, or first page of a PDF) | WebP (JPEG accepted), 1080 px wide at most, 300 KB |
| `poster` (cover of a video) | same as `image` |
| `clip` (optional) | 6 s at most, 480p, no sound, MP4 (H.264) or WebM, 2 MB |
| `thumbnail` | 320 px wide, 50 KB, first media of each variant only; kept after the purge |
| `image` of a PDF (`carousel_pdf`) | one image per page, 1080 x 1350, pages 1 to the last (20 at most), one call per page with `page`; `page` above 1 on another media: `preview_page_not_pdf` |

The same file (same `url` or `local_path`) used by several variants of the post needs one upload. Example commands (from the Kom360 guide):

```
ffmpeg -i original.jpg -vf "scale='min(1080,iw)':-2" -c:v libwebp -quality 75 preview.webp
ffmpeg -ss 1 -i video.mp4 -frames:v 1 -vf "scale='min(1080,iw)':-2" -c:v libwebp -quality 75 poster.webp
ffmpeg -ss 0 -t 6 -i video.mp4 -an -vf "scale=-2:480" -c:v libx264 -crf 30 -pix_fmt yuv420p -movflags +faststart clip.mp4
curl -X PUT -H "Content-Type: image/webp" -H "x-upsert: true" --data-binary @preview.webp "$UPLOAD_URL"
```

Refusals: `preview_too_large`, `preview_bad_type`, `preview_bad_dimensions` (make it lighter and ask for a new link); `preview_quota` (stop uploading previews: the post stays readable by its link or path); `preview_not_uploaded` (upload first); `preview_kind_mismatch`, `preview_too_many`, `preview_page_not_pdf`.

## Adding variants to an existing post

`Kom360:submit_post` with the **same slug** adds the variants of the accounts missing from the post and leaves the others untouched (same checks as a creation); the answer lists `added_variants` (`created: false`). If every requested variant already exists, nothing is written: refusal `post_exists` (change a variant with `Kom360:submit_post_revision`). A whole-post memo (a memo without a variant) is answered the same way, with `memo` (its id) and `reply`: the reply closes it. A whole-post memo of kind `note` changes no status: do only what it asks, and `reply` alone closes it, even without a new variant.
