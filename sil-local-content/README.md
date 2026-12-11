# SIL Local Content

**Local SEO content for service businesses, from brief to publish-ready, scored 90+.**

Built for SearchItLocal (SIL) client work: Australian local service businesses
(trades, clinics, professional services) that win on the map pack and
`[service] [suburb]` searches.

## What It Does

| Content type | Output |
|---|---|
| Service pages | Brief → draft → `Service` + `LocalBusiness` schema |
| Suburb / service-area pages | Unique local angle per suburb + doorway-page duplicate check |
| Google Business Profile posts | Monthly 4-post batches, policy-safe |
| Local blog posts | Cost guides, seasonal and council explainers that link to money pages |
| FAQ blocks | Direct answers + `FAQPage` schema |

Every piece goes through a local signal audit and the content-ops expert panel
(Local SEO Strategist, Doorway Page Auditor, Local Homeowner, AU Compliance
Reviewer, Australian Editor, AI Writing Detector) until it scores 90+.

## Quick Start

```bash
# 1. Create a client profile
cp sil-local-content/config/client.example.json sil-local-content/config/clients/my-client.json
# edit it: services, suburbs + local notes, NAP, trust signals, case studies

# 2. In Claude Code
"SIL content: 5 suburb pages for blocked drains for my-client"
```

## Script

`scripts/local_brief.py` (stdlib only):

```bash
# Brief skeleton
python sil-local-content/scripts/local_brief.py brief \
  --client sil-local-content/config/client.example.json \
  --type suburb --service "Blocked Drains" --suburb "Example Heights"

# JSON-LD schema
python sil-local-content/scripts/local_brief.py schema \
  --client sil-local-content/config/client.example.json \
  --type service --service "Blocked Drains"

# Doorway-page check (exit code 1 if any pair is too similar)
python sil-local-content/scripts/local_brief.py dupes drafts/*.md \
  --threshold 0.6 --strip "Example Heights" --strip "Testford"
```

## Architecture

```
sil-local-content/
├── SKILL.md                      # 8-step workflow
├── config/
│   ├── client.example.json       # Client profile template (fictional data)
│   └── clients/                  # Your client profiles (keep private)
├── references/
│   ├── content-types.md          # Specs per content type
│   ├── local-seo-checklist.md    # Local signal audit
│   ├── au-style.md               # Australian English rules
│   └── experts-local.md          # Local SEO expert panel
└── scripts/local_brief.py        # Brief, schema, duplicate check
```

Depends on `content-ops/` (expert panel + humanizer) and optionally `seo-ops/`
(GSC keyword data).

## Privacy

Client profiles contain real business data. Keep `config/clients/*.json` out of
public commits, and run `python3 security/sanitizer.py --scan --dir . --recursive`
before committing.

## License

MIT


---

<div align="center">

**🧠 [Want these built and managed for you? →](https://singlebrain.com/?utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills)**

*This is how we build agents at [Single Brain](https://singlebrain.com/?utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills) for our clients.*

[Single Grain](https://www.singlegrain.com/?utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills) · our marketing agency

📬 **[Level up your marketing with 14,000+ marketers and founders →](https://levelingup.beehiiv.com/subscribe)** *(free)*

</div>
