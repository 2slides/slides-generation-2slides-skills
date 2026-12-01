#!/usr/bin/env python3
"""
Slide References: look up how real, published decks structure a slide before
generating one, so AI-made decks stop looking generic ("unslop" the deck).

Three subcommands, one per REST endpoint (MCP twins in brackets):
  search  GET /slide-references/search                     [slide_references_search]
  deck    GET /slide-references/decks/{slug}               [deck_structure_get]
  slide   GET /slide-references/decks/{slug}/pages/{page}  [slide_reference_get]

Access: requires an active 2Slides Pro subscription (monthly or yearly).
Subscribers are charged 0 credits. Without a subscription the API returns
403 SUBSCRIPTION_REQUIRED; subscribe at https://2slides.com/pricing.
"""

import os
import sys
import json
import base64
import argparse
from typing import Any, Dict, Optional
from urllib.parse import quote

import requests

from api_constants import (
    API_BASE_URL,
    SLIDE_REFERENCE_NARRATIVE_ROLES,
    SLIDE_REFERENCE_DECK_TYPES,
    SLIDE_REFERENCE_MAX_LIMIT,
)

UPGRADE_URL = "https://2slides.com/pricing"


class SubscriptionRequired(Exception):
    """The API key's account has no active 2Slides Pro subscription."""


def get_api_key() -> str:
    """Get API key from environment variable."""
    api_key = os.environ.get("SLIDES_2SLIDES_API_KEY")
    if not api_key:
        raise ValueError(
            "API key not found. Set SLIDES_2SLIDES_API_KEY environment variable.\n"
            "Get your API key from: https://2slides.com/api"
        )
    return api_key


def _get(path: str, params: Optional[Dict[str, Any]] = None, api_key: Optional[str] = None) -> Dict[str, Any]:
    if api_key is None:
        api_key = get_api_key()
    response = requests.get(
        f"{API_BASE_URL}/slide-references{path}",
        headers={"Authorization": f"Bearer {api_key}"},
        params={k: v for k, v in (params or {}).items() if v not in (None, "")},
        timeout=60,
    )
    try:
        body = response.json()
    except ValueError:
        body = {}

    if response.status_code == 403 and body.get("code") == "SUBSCRIPTION_REQUIRED":
        raise SubscriptionRequired(
            body.get("error")
            or f"Slide References requires an active 2Slides Pro subscription. Subscribe at {UPGRADE_URL}"
        )
    if not response.ok or not body.get("success"):
        raise ValueError(f"API error ({response.status_code}): {body.get('error') or response.text[:300]}")
    return body["data"]


def search(
    slide_type: Optional[str] = None,
    narrative_role: Optional[str] = None,
    deck_type: Optional[str] = None,
    chart_type: Optional[str] = None,
    layout_pattern: Optional[str] = None,
    query: Optional[str] = None,
    limit: int = 8,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Search reviewed reference slides. Returns {"results": [...], "total": n}."""
    return _get(
        "/search",
        {
            "slideType": slide_type,
            "narrativeRole": narrative_role,
            "deckType": deck_type,
            "chartType": chart_type,
            "layoutPattern": layout_pattern,
            "query": query,
            "limit": max(1, min(limit, SLIDE_REFERENCE_MAX_LIMIT)),
        },
        api_key,
    )


def deck_structure(slug: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    """Sections and per-page labels of one reference deck."""
    return _get(f"/decks/{quote(slug, safe='')}", api_key=api_key)


def slide_reference(slug: str, page: int, include_image: bool = False, api_key: Optional[str] = None) -> Dict[str, Any]:
    """One reference slide: labels, layout description and PPTX layout spec."""
    params = {"includeImage": "true"} if include_image else None
    return _get(f"/decks/{quote(slug, safe='')}/pages/{page}", params, api_key)


def _print_search(data: Dict[str, Any]) -> None:
    results = data.get("results", [])
    print(f"✓ {len(results)} reference slide(s)\n", file=sys.stderr)
    for i, r in enumerate(results, 1):
        deck = r.get("deck", {})
        charts = ", ".join(r.get("chartTypes") or []) or "-"
        print(f"{i}. {r.get('title') or '(untitled)'}")
        print(f"   deck: {deck.get('name')}  [{deck.get('slug')}, page {r.get('page')}]")
        print(f"   type: {r.get('slideType')} · role: {r.get('narrativeRole')} · layout: {r.get('layoutPattern')} · charts: {charts}")
        print(f"   {r.get('caption') or ''}")
        print(f"   image: {r.get('previewImageUrl')}")
        print()


def _print_deck(data: Dict[str, Any]) -> None:
    deck = data.get("deck", {})
    print(f"{deck.get('name')}  ({deck.get('deckType')}, {deck.get('pageCount')} pages)")
    print(f"{deck.get('url')}\n")
    pages = {p["page"]: p for p in data.get("pages", [])}
    for s in data.get("sections", []):
        print(f"## {s.get('name')}  [{s.get('role')}]  pages {s.get('first_page')}-{s.get('last_page')}")
        for n in range(s.get("first_page", 0), s.get("last_page", -1) + 1):
            p = pages.get(n)
            if p:
                print(f"   {n:>3}. {p.get('slideType'):<22} {p.get('layoutPattern') or '':<20} {p.get('title') or ''}")
        print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Slide References: real, reviewed slides as structure references (2Slides Pro, 0 credits)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Find revenue bridges in earnings decks
  %(prog)s search --slide-type waterfall_bridge --deck-type earnings_results --query "revenue bridge"

  # Plan a deck from a real one: sections and per-page slide types
  %(prog)s deck rolls-royce-full-year-results-2024-ppt

  # Open one slide with its layout spec (and save the image)
  %(prog)s slide rolls-royce-full-year-results-2024-ppt 9 --save-image ref.webp

Requires an active 2Slides Pro subscription: https://2slides.com/pricing
        """,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search reference slides")
    p_search.add_argument("--slide-type", help="e.g. kpi_cards, trend_chart, waterfall_bridge, financial_table, timeline_roadmap "
                                               "(an invalid value returns the full list)")
    p_search.add_argument("--narrative-role", choices=SLIDE_REFERENCE_NARRATIVE_ROLES)
    p_search.add_argument("--deck-type", choices=SLIDE_REFERENCE_DECK_TYPES)
    p_search.add_argument("--chart-type", help="Chart form the slide must contain, e.g. bar, line, waterfall, pie_donut, table, map")
    p_search.add_argument("--layout-pattern", help="e.g. title_single_visual, two_column, three_column, grid_4plus, sidebar_main")
    p_search.add_argument("--query", help="Free text, e.g. \"revenue bridge\"")
    p_search.add_argument("--limit", type=int, default=8, help=f"Max results (1-{SLIDE_REFERENCE_MAX_LIMIT}, default 8)")
    p_search.add_argument("--json", action="store_true", help="Output raw JSON")

    p_deck = sub.add_parser("deck", help="Narrative structure of one reference deck")
    p_deck.add_argument("slug", help="Deck slug from a search result (deck.slug)")
    p_deck.add_argument("--json", action="store_true", help="Output raw JSON")

    p_slide = sub.add_parser("slide", help="One reference slide in detail")
    p_slide.add_argument("slug", help="Deck slug")
    p_slide.add_argument("page", type=int, help="Page number (1-based)")
    p_slide.add_argument("--save-image", metavar="PATH", help="Download the slide image inline and save it to PATH")

    args = parser.parse_args()

    try:
        if args.command == "search":
            data = search(args.slide_type, args.narrative_role, args.deck_type, args.chart_type,
                          args.layout_pattern, args.query, args.limit)
            print(json.dumps(data, indent=2, ensure_ascii=False)) if args.json else _print_search(data)
        elif args.command == "deck":
            data = deck_structure(args.slug)
            print(json.dumps(data, indent=2, ensure_ascii=False)) if args.json else _print_deck(data)
        else:
            data = slide_reference(args.slug, args.page, include_image=bool(args.save_image))
            image = data.pop("image", None)
            if args.save_image and image and image.get("data"):
                with open(args.save_image, "wb") as f:
                    f.write(base64.b64decode(image["data"]))
                print(f"✓ Image saved to {args.save_image}", file=sys.stderr)
            print(json.dumps(data, indent=2, ensure_ascii=False))
    except SubscriptionRequired as e:
        print(f"Subscription required: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
