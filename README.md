# novaprovt-ig

Publishes images from `queue.json` to Instagram via the Graph API (GitHub Actions).

Entry: `id`, `images` (JPEG paths, 1 = single post, 2-10 = carousel), `caption`, `publish_at` (UTC ISO, e.g. `2026-12-13T09:00:00Z`; `null` = manual only), `status: "pending"`.
Secrets: `IG_TOKEN`, `IG_USER_ID`.
