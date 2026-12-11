#!/usr/bin/env python3
"""SIL Local Content helper: brief skeletons, LocalBusiness/Service schema, and
near-duplicate checks for suburb pages.

Standard library only.

Examples:
  python local_brief.py brief  --client config/client.example.json --type suburb \
      --service "Blocked Drains" --suburb "Example Heights"
  python local_brief.py schema --client config/client.example.json --type service \
      --service "Blocked Drains"
  python local_brief.py dupes drafts/*.md --threshold 0.6
"""

from __future__ import annotations

import argparse
import difflib
import itertools
import json
import re
import sys
from pathlib import Path

CONTENT_TYPES = ("service", "suburb", "gbp", "blog", "faq")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def load_client(path: str) -> dict:
    p = Path(path)
    if not p.is_file():
        sys.exit(f"Error: client profile not found: {path}\n"
                 "Copy config/client.example.json to config/clients/<slug>.json and fill it in.")
    try:
        client = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"Error: {path} is not valid JSON: {exc}")
    missing = [k for k in ("business_name", "phone", "website", "address", "services", "service_areas")
               if not client.get(k)]
    if missing:
        sys.exit(f"Error: client profile is missing required fields: {', '.join(missing)}")
    return client


def find_area(client: dict, suburb: str | None) -> dict | None:
    if not suburb:
        return None
    for area in client.get("service_areas", []):
        if area.get("suburb", "").lower() == suburb.lower():
            return area
    return None


def city_of(client: dict) -> str:
    return client.get("city") or client["address"].get("suburb", "")


# --------------------------------------------------------------------------- brief

def build_brief(client: dict, ctype: str, service: str | None, suburb: str | None) -> str:
    if ctype in ("service", "suburb") and not service:
        sys.exit("Error: --service is required for service and suburb pages.")
    if ctype == "suburb" and not suburb:
        sys.exit("Error: --suburb is required for suburb pages.")

    name = client["business_name"]
    area = find_area(client, suburb)
    place = suburb or city_of(client)

    if ctype in ("service", "suburb"):
        keyword = f"{service} {place}".lower()
        h1 = f"{service} {place}" if ctype == "suburb" else f"{service} in {place}"
        slug = f"{slugify(service)}-{slugify(place)}" if ctype == "suburb" else slugify(service)
        title = f"{service} {place} | {name}"
    elif ctype == "blog":
        keyword = "[CONFIRM: target keyword]"
        h1 = "[CONFIRM: H1]"
        slug = "[slug]"
        title = f"[Title] | {name}"
    else:
        keyword = f"{(service or client['primary_category'])} {place}".lower()
        h1 = slug = title = "n/a"

    lines = [
        f"# Content Brief — {name}",
        "",
        f"- **Content type:** {ctype}",
        f"- **Target keyword:** {keyword}",
        "- **Secondary keywords:** [3–6 from research]",
        "- **Search intent:** [transactional | commercial | informational]",
        f"- **Title tag ({len(title)}/60):** {title}" + ("  ⚠️ over 60" if len(title) > 60 else ""),
        "- **Meta description (≤155):** [write]",
        f"- **URL slug:** /{slug}/",
        f"- **H1:** {h1}",
        "",
        "## H2 outline",
        "- [from references/content-types.md]",
        "",
    ]

    if ctype == "suburb":
        lines += ["## Unique local angle (≥ 2 facts, mandatory)"]
        if area and area.get("notes"):
            lines.append(f"- From profile: {area['notes']}")
        else:
            lines.append(f"- ⚠️ No notes for {suburb} in the client profile — research needed")
        jobs = [c for c in client.get("case_studies", [])
                if c.get("suburb", "").lower() == (suburb or "").lower()]
        for job in jobs:
            lines.append(f"- Case study: {job['summary']}")
        lines.append("- [add more]")
        lines.append("")
        nearby = [a["suburb"] for a in client["service_areas"]
                  if a.get("suburb", "").lower() != (suburb or "").lower()]
        lines += ["## Nearby suburbs to mention/link", *(f"- {s}" for s in nearby), ""]

    lines += [
        "## Internal links",
    ]
    if ctype == "suburb":
        lines.append(f"- Up to service page: /{slugify(service)}/")
    if ctype == "service":
        for a in client["service_areas"]:
            lines.append(f"- Down to suburb page: /{slugify(service)}-{slugify(a['suburb'])}/ (if it exists)")
    lines += ["- Contact / booking page", ""]

    usps = client.get("usps") or []
    lines += ["## Trust signals available (profile only)"]
    lines += [f"- {u}" for u in usps] or ["- none listed"]
    trust = client.get("trust", {})
    for k, v in trust.items():
        if v in (None, "", [], False) or (isinstance(v, str) and v.startswith("[CONFIRM")):
            lines.append(f"- [CONFIRM: {k}]")
        else:
            lines.append(f"- {k}: {v}")
    lines += [
        "",
        f"## CTA\n- Call {client['phone']} / book online",
        "",
        "## Schema",
        f"- Run: `local_brief.py schema --type {ctype}`",
        "",
        "## Brand rules",
        *(f"- {r}" for r in client.get("brand_rules", [])),
    ]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- schema

def local_business(client: dict) -> dict:
    addr = client["address"]
    node = {
        "@type": client.get("schema_type", "LocalBusiness"),
        "@id": client["website"].rstrip("/") + "/#business",
        "name": client["business_name"],
        "url": client["website"],
        "telephone": client["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": addr.get("street"),
            "addressLocality": addr.get("suburb"),
            "addressRegion": addr.get("state"),
            "postalCode": addr.get("postcode"),
            "addressCountry": addr.get("country", "AU"),
        },
        "areaServed": [{"@type": "Place", "name": f"{a['suburb']} {addr.get('state', '')} {a.get('postcode', '')}".strip()}
                       for a in client["service_areas"]],
    }
    if client.get("email"):
        node["email"] = client["email"]
    if client.get("geo"):
        node["geo"] = {"@type": "GeoCoordinates",
                       "latitude": client["geo"]["lat"], "longitude": client["geo"]["lng"]}
    if client.get("opening_hours"):
        node["openingHours"] = client["opening_hours"]
    # Only include ratings when real values are in the profile.
    trust = client.get("trust", {})
    if trust.get("google_rating") and trust.get("review_count"):
        node["aggregateRating"] = {"@type": "AggregateRating",
                                   "ratingValue": trust["google_rating"],
                                   "reviewCount": trust["review_count"]}
    return node


def build_schema(client: dict, ctype: str, service: str | None, suburb: str | None) -> dict:
    biz = local_business(client)
    graph = [biz]
    if ctype in ("service", "suburb"):
        if not service:
            sys.exit("Error: --service is required for service/suburb schema.")
        svc = {
            "@type": "Service",
            "serviceType": service,
            "provider": {"@id": biz["@id"]},
            "areaServed": biz["areaServed"],
        }
        if ctype == "suburb":
            if not suburb:
                sys.exit("Error: --suburb is required for suburb schema.")
            area = find_area(client, suburb) or {}
            state = client["address"].get("state", "")
            svc["areaServed"] = {"@type": "Place",
                                 "name": f"{suburb} {state} {area.get('postcode', '')}".strip()}
            svc["name"] = f"{service} {suburb}"
        graph.append(svc)
    elif ctype == "blog":
        graph.append({"@type": "Article", "headline": "[CONFIRM: headline]",
                      "publisher": {"@id": biz["@id"]}})
    elif ctype == "faq":
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": "[Question]",
             "acceptedAnswer": {"@type": "Answer", "text": "[Answer]"}}]})
    return {"@context": "https://schema.org", "@graph": graph}


# --------------------------------------------------------------------------- dupes

def normalise(text: str, strip_terms: list[str]) -> list[str]:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)  # drop code/schema blocks
    text = text.lower()
    for term in strip_terms:
        text = text.replace(term.lower(), " ")
    return re.findall(r"[a-z0-9']+", text)


def check_dupes(paths: list[str], threshold: float, strip_terms: list[str]) -> int:
    files = [Path(p) for p in paths if Path(p).is_file()]
    if len(files) < 2:
        sys.exit("Error: need at least two existing files to compare.")
    tokens = {f: normalise(f.read_text(encoding="utf-8"), strip_terms) for f in files}
    flagged = 0
    rows = []
    for a, b in itertools.combinations(files, 2):
        ratio = difflib.SequenceMatcher(None, tokens[a], tokens[b], autojunk=False).ratio()
        rows.append((ratio, a, b))
    for ratio, a, b in sorted(rows, reverse=True):
        mark = "❌" if ratio >= threshold else "✅"
        flagged += ratio >= threshold
        print(f"{mark} {ratio:.2f}  {a.name}  ↔  {b.name}")
    print(f"\n{flagged} pair(s) at or over {threshold:.2f}." +
          (" Rewrite these — suburb-swapped templates are doorway pages." if flagged else ""))
    return 1 if flagged else 0


# --------------------------------------------------------------------------- cli

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    for cmd, help_text in (("brief", "Print a Markdown brief skeleton"),
                           ("schema", "Print JSON-LD schema")):
        p = sub.add_parser(cmd, help=help_text)
        p.add_argument("--client", required=True, help="Path to client profile JSON")
        p.add_argument("--type", required=True, choices=CONTENT_TYPES, dest="ctype")
        p.add_argument("--service", help="Service name, e.g. 'Blocked Drains'")
        p.add_argument("--suburb", help="Suburb name (suburb pages)")

    d = sub.add_parser("dupes", help="Flag near-duplicate drafts (doorway-page check)")
    d.add_argument("files", nargs="+", help="Draft files (Markdown or text)")
    d.add_argument("--threshold", type=float, default=0.6, help="Similarity ratio that fails (default 0.6)")
    d.add_argument("--strip", action="append", default=[],
                   help="Term to ignore when comparing, e.g. each suburb name (repeatable)")

    args = parser.parse_args()
    if args.cmd == "dupes":
        sys.exit(check_dupes(args.files, args.threshold, args.strip))

    client = load_client(args.client)
    if args.cmd == "brief":
        print(build_brief(client, args.ctype, args.service, args.suburb), end="")
    else:
        print(json.dumps(build_schema(client, args.ctype, args.service, args.suburb), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
