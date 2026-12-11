---
name: sil-local-content
description: >-
  Plan, brief, write and quality-gate local SEO content for SearchItLocal (SIL)
  clients — Australian local service businesses. Handles service pages,
  suburb/service-area pages, Google Business Profile posts, local blog posts and
  FAQ blocks, with LocalBusiness/Service schema and a near-duplicate check so
  location pages never turn into doorway pages. Use when asked to: "sil content",
  "SIL task for content", "write a suburb page", "service area page for [client]",
  "GBP posts for [client]", "local blog for [client]", "content brief for [client]",
  "location pages", "local SEO content".
---

## Preamble (runs on skill start)

```bash
# Version check (silent if up to date)
python3 telemetry/version_check.py 2>/dev/null || true

# Telemetry opt-in (first run only, then remembers your choice)
python3 telemetry/telemetry_init.py 2>/dev/null || true
```

> **Privacy:** This skill logs usage locally to `~/.ai-marketing-skills/analytics/`. Remote telemetry is opt-in only. No code, file paths, or repo content is ever collected. See `telemetry/README.md`.

---

# SIL Local Content

End-to-end content workflow for local service businesses: intake → research →
brief → draft → local-signal audit → expert panel (90+) → publish-ready output.

Everything is written in **Australian English** (see `references/au-style.md`).

---

## Step 1: Load the Client Profile

Every job starts from a client profile. Look for `config/clients/<client-slug>.json`.
If none exists, copy `config/client.example.json`, fill it in from what the user
gives you (website, GBP, services, service areas, USPs, licences, reviews), and save it.

**Required fields:** business name, primary category, services, service areas
(suburbs + postcodes), NAP (name/address/phone), website URL, tone.
If a required field is missing and cannot be inferred from the client's site, ask
once, in one message — don't drip questions.

Never invent facts about the client: licence numbers, years in business, awards,
review counts, prices, guarantees. If it's not in the profile or on their site,
leave a `[CONFIRM: …]` placeholder.

---

## Step 2: Pick the Content Type

| Request | Content type | Spec |
|---|---|---|
| "page for [service]" | Service page | `references/content-types.md#service-page` |
| "page for [suburb]" / "location pages" | Suburb (service-area) page | `references/content-types.md#suburb-page` |
| "GBP posts" | Google Business Profile posts | `references/content-types.md#gbp-post` |
| "blog" / "article" | Local blog post | `references/content-types.md#local-blog` |
| "FAQs" | FAQ block + FAQPage schema | `references/content-types.md#faq-block` |

Read the spec for word counts, structure and required local signals.

For batches (e.g. 10 suburb pages), plan the whole set first: list every page,
its unique local angle (Step 3), and target keyword, and confirm with the user
before writing more than 3.

---

## Step 3: Research

Use what's available; skip what isn't and say so.

1. **Keywords** — If the client's GSC is connected, run the seo-ops tools:
   `python seo-ops/gsc_client.py --striking --json` for quick wins and
   `python seo-ops/gsc_client.py --queries 100 --json` for existing demand.
   Otherwise build a keyword set from patterns: `[service] [suburb]`,
   `[service] near me`, `[problem] [suburb]`, `emergency/same day [service]`,
   `[service] cost [city]`.
2. **SERP / competitors** — Note who ranks in the map pack and top 5 organic for
   the main keyword: page type, length, H2 topics, schema used, gaps.
3. **Unique local angle (mandatory for suburb pages)** — At least 2 facts that
   are true *only* for this suburb and relevant to the service: housing stock
   (e.g. federation homes, 70s brick veneer, new estates), local water/soil/climate
   issues, council rules, landmarks the client actually services near, real jobs
   done there (from the profile's `case_studies`). No filler like "X is a vibrant
   suburb with great cafes".
4. **Questions** — Pull People Also Ask–style questions and the client's own FAQs.

---

## Step 4: Write the Brief

Generate the skeleton with the script, then complete it:

```bash
python sil-local-content/scripts/local_brief.py brief \
  --client sil-local-content/config/clients/<client-slug>.json \
  --type suburb --service "Blocked Drains" --suburb "Example Heights"
```

The brief must contain: target keyword + 3–6 secondary keywords, search intent,
title tag (≤ 60 chars), meta description (≤ 155 chars), URL slug, H1, H2 outline,
unique local angle, internal links (service page ↔ suburb pages ↔ contact),
CTA, and the schema type to attach.

Show the brief to the user before drafting unless they asked for straight-through.

---

## Step 5: Draft

Write to the brief and the content-type spec. Rules:

- Lead with what the customer needs (problem → fix → how to book), not company history.
- Phone number and primary CTA above the fold and repeated at the end.
- Use the keyword naturally in the H1, first 100 words, one H2, title and meta. No stuffing.
- Mention the suburb where it reads naturally, not in every paragraph.
- Include trust signals **only** from the profile: licences, insurance, reviews, guarantees.
- AU spelling and terms throughout (`references/au-style.md`).
- Generate schema JSON-LD:
  ```bash
  python sil-local-content/scripts/local_brief.py schema \
    --client sil-local-content/config/clients/<client-slug>.json \
    --type suburb --service "Blocked Drains" --suburb "Example Heights"
  ```

---

## Step 6: Local Signal Audit + Duplicate Check

1. Run through `references/local-seo-checklist.md`. Fix every failed item.
2. For suburb pages (or any batch), run the duplicate check over all drafts:
   ```bash
   python sil-local-content/scripts/local_brief.py dupes drafts/*.md --threshold 0.6 \
     --strip "Example Heights" --strip "Testford"   # one --strip per suburb name
   ```
   Any pair over the threshold must be rewritten until it passes — that's a doorway
   page risk. Swapping suburb names is not a rewrite.

---

## Step 7: Expert Panel (90+)

Run the content-ops expert panel (`content-ops/SKILL.md`) on each piece, with:

- Rubric: `content-ops/scoring-rubrics/content-quality.md` (blog, GBP) or
  `conversion-quality.md` (service and suburb pages).
- Base panel: `references/experts-local.md` plus the AI Writing Detector
  (`content-ops/experts/humanizer.md`, 1.5x weight).
- Loop until 90+ or 3 rounds, as content-ops specifies.

---

## Step 8: Output

For each piece deliver, in this order:

```
## [Page title] — Panel score: [N]/100

**URL:** /[slug]/
**Title tag:** …
**Meta description:** …
**Target keyword:** …

[Final content in Markdown]

### Schema (JSON-LD)
[script output]

### Internal links to add
- From: … → To: … (anchor: …)

### [CONFIRM] items for the client
- …
```

Save files to `output/<client-slug>/<YYYY-MM-DD>/<slug>.md` unless the user wants
them elsewhere. For batches, add an `index.md` listing every page, keyword and score.

---

## Reference Files

| File | Purpose | When to read |
|---|---|---|
| `references/content-types.md` | Specs per content type | Step 2 |
| `references/local-seo-checklist.md` | Local signal audit | Step 6 |
| `references/au-style.md` | Australian English + terms | Every draft |
| `references/experts-local.md` | Local SEO expert panel | Step 7 |
| `config/client.example.json` | Client profile template | Step 1 |
| `scripts/local_brief.py` | Brief, schema, duplicate check | Steps 4–6 |
