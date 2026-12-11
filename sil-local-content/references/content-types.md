# Content Type Specs

## service-page

One page per core service. The page that should rank for `[service] [city]`.

- **Length:** 800–1,400 words
- **Structure:**
  1. H1: `[Service] in [City/Region]` (or a benefit-led version with the keyword)
  2. Intro (≤ 80 words): problem, promise, phone + CTA
  3. H2: What's included / types of [service]
  4. H2: Signs you need [service] (problem awareness)
  5. H2: Our process (3–5 steps)
  6. H2: Pricing guidance (ranges or "what affects the cost" — never invented prices)
  7. H2: Why choose [Business] (trust signals from profile only)
  8. H2: Areas we service (linked list to suburb pages)
  9. H2: FAQs (4–6, with FAQPage schema)
  10. Closing CTA
- **Schema:** `Service` with `provider` → `LocalBusiness` (+ `FAQPage`)

## suburb-page

Service-area page for `[service] [suburb]`. Highest doorway-page risk — must be
genuinely useful to someone in that suburb.

- **Length:** 500–900 words
- **Must include:**
  - ≥ 2 suburb-specific facts relevant to the service (see SKILL.md Step 3)
  - A real job or review from that suburb/nearby, if the profile has one
  - Response time / travel info from the client's base
  - Nearby suburbs serviced (linked where pages exist)
  - Link up to the parent service page
- **Structure:** H1 `[Service] [Suburb]` → intro + CTA → local angle section →
  services offered here → job/review → FAQ (2–4 suburb-relevant) → CTA
- **Schema:** `Service` with `areaServed` = the suburb (`Place`)
- **Duplicate check:** must pass `local_brief.py dupes` against all sibling pages

## gbp-post

Google Business Profile update posts.

- **Length:** 100–300 words (first 80 characters carry the hook — they show in the preview)
- **Types:** Update, Offer (needs real offer + dates from client), Event
- **Rules:** one topic per post, one CTA button (Call / Book / Learn more),
  no phone numbers in the body (GBP may reject), no ALL CAPS, no hashtags.
- **Batch default:** 4 posts per month — 1 service highlight, 1 job/case study,
  1 seasonal tip, 1 trust/review post.
- **Image note:** suggest a real-photo brief (job site, team, van). Never stock.

## local-blog

Informational posts that capture `how / why / cost / when` searches and link to
service pages.

- **Length:** 1,000–1,800 words
- **Angles that work locally:** cost guides for the city, seasonal problems
  (storm season, summer, winter), council/regulation explainers, "X vs Y" choices,
  checklists before booking.
- **Structure:** answer in first 100 words → H2 sections → local context →
  when to call a pro → CTA + link to service page.
- **Schema:** `Article` (+ `FAQPage` if FAQs included)

## faq-block

Standalone FAQ for a page or GBP Q&A.

- 4–8 questions, each answer 40–80 words, first sentence answers directly.
- Questions phrased the way customers ask them (from PAA, calls, reviews).
- **Schema:** `FAQPage`
