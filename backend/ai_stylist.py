"""Gemini-powered Personal Stylist & Outfit Concierge for STYLE POINT."""

from __future__ import annotations

import json
import re
from typing import Any

LEGACY_MODEL_PREFIXES = ("gemini-2.5", "gemini-2.0", "gemini-1.5")

STYLIST_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "reply": {
            "type": "string",
            "description": "Concise, helpful Indian wardrobe and styling advice tailored to the user's request.",
        },
        "recommended_slugs": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Up to 4 exact product slugs selected strictly from the provided STYLE POINT catalog.",
        },
        "follow_up_hint": {
            "type": "string",
            "description": "Short suggestion for a follow-up question or filter tweak.",
        },
    },
    "required": ["reply", "recommended_slugs", "follow_up_hint"],
}

_STOP_WORDS = frozenset(
    {
        "for",
        "the",
        "and",
        "with",
        "under",
        "below",
        "want",
        "need",
        "some",
        "best",
        "show",
        "find",
        "suggest",
        "outfit",
        "clothes",
        "style",
        "good",
        "nice",
        "near",
    }
)


def resolve_gemini_model(configured_model: str | None) -> str:
    """Return a current supported Gemini model, substituting deprecated prefixes."""
    model = (configured_model or "gemini-helium").strip() or "gemini-helium"
    lowered = model.lower()
    if any(lowered.startswith(prefix) for prefix in LEGACY_MODEL_PREFIXES):
        return "gemini-helium"
    return model


def _build_catalog_context(products: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for p in products:
        price_rs = round(int(p.get("priceCents", 0)) / 100)
        lines.append(
            f"- slug={p['slug']} | name={p['name']} | brand={p['brandLine']} | "
            f"category={p['category']} | color={p.get('colorName', '')} | "
            f"price=Rs.{price_rs} | stock={p.get('stock', 0)} | tagline={p.get('tagline', '')}"
        )
    return "\n".join(lines)


def _match_catalog_fallback(
    prompt: str, products: list[dict[str, Any]], max_items: int = 4
) -> dict[str, Any]:
    """Deterministic local fallback when GEMINI_API_KEY is not configured yet."""
    lowered = prompt.lower()
    budget_match = re.search(r"(?:under|below|max|within|rs\.?|₹)\s*(\d{3,5})", lowered)
    budget_cents = int(budget_match.group(1)) * 100 if budget_match else 200000

    tokens = [
        tok for tok in re.findall(r"[a-z0-9']+", lowered)
        if len(tok) >= 3 and tok not in _STOP_WORDS
    ]

    scored: list[tuple[int, int, dict[str, Any]]] = []
    for p in products:
        if int(p.get("stock", 0)) <= 0:
            continue
        if int(p.get("priceCents", 0)) > budget_cents:
            continue
        haystack = " ".join(
            [
                str(p.get("slug", "")),
                str(p.get("name", "")),
                str(p.get("brandLine", "")),
                str(p.get("category", "")),
                str(p.get("tagline", "")),
                str(p.get("description", "")),
                str(p.get("colorName", "")),
            ]
        ).lower()
        score = sum(3 if tok in p.get("category", "").lower() or tok in p.get("name", "").lower() else 1 for tok in tokens if tok in haystack)
        if "watch" in lowered or "fastrack" in lowered or "ap " in lowered:
            if p.get("category") == "Watches":
                score += 6
        if ("sport" in lowered or "running" in lowered or "sneaker" in lowered or "gym" in lowered) and p.get("category") == "Sports Shoes":
            score += 7
        if "shoe" in lowered and p.get("category") in {"Formal Shoes", "Sports Shoes"}:
            score += 5
        if ("bag" in lowered or "backpack" in lowered or "college" in lowered or "travel" in lowered or "duffel" in lowered or "rucksack" in lowered) and p.get("category") == "College & Travel Bags":
            score += 7
        if ("t-shirt" in lowered or "tshirt" in lowered or "tee" in lowered or "doomsday" in lowered) and p.get("category") in {"T-Shirts & Streetwear", "Jackets & Sweatshirts"}:
            score += 6
        if ("winter" in lowered or "coat" in lowered or "sweater" in lowered) and p.get("category") in {"Winter Store", "Jackets & Sweatshirts"}:
            score += 5
        if ("jacket" in lowered or "sweatshirt" in lowered or "hoodie" in lowered or "puffer" in lowered or "bomber" in lowered) and p.get("category") in {"Jackets & Sweatshirts", "Active & Inners"}:
            score += 5
        if ("wedding" in lowered or "ethnic" in lowered or "kurta" in lowered or "saree" in lowered) and p.get("category") in {"Women Ethnic", "Men Traditional"}:
            score += 5
        if ("gen-z" in lowered or "genz" in lowered or "street" in lowered) and p.get("brandLine") == "FLIPKART GEN-Z MEN":
            score += 5
        if p.get("featured"):
            score += 1
        scored.append((score, int(p.get("reviewsCount", 0)), p))

    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    picks = [item[2] for item in scored[:max_items]] or [p for p in products if int(p.get("stock", 0)) > 0][:max_items]
    total_rs = sum(int(p.get("priceCents", 0)) for p in picks) / 100
    return {
        "reply": (
            f"Here are {len(picks)} curated in-stock Style Points picks matching \"{prompt}\" "
            f"(bundle total Rs.{total_rs:,.2f}, all under Rs.2,000 per piece). "
            "Configure GEMINI_API_KEY in .env to enable live Gemini AI conversational styling."
        ),
        "recommended_slugs": [p["slug"] for p in picks],
        "follow_up_hint": "Try asking for a wedding kurta with watch and formal shoes, or winter jackets under Rs.1,500.",
    }


def generate_stylist_advice(
    prompt: str,
    products: list[dict[str, Any]],
    *,
    api_key: str,
    model: str = "gemini-helium",
    previous_interaction_id: str | None = None,
) -> dict[str, Any]:
    """Generate structured styling recommendations verified against the active catalog."""
    slug_map = {str(p["slug"]): p for p in products if int(p.get("stock", 0)) > 0}
    resolved_model = resolve_gemini_model(model)

    if not api_key:
        fallback = _match_catalog_fallback(prompt, products)
        selected = [slug_map[s] for s in fallback["recommended_slugs"] if s in slug_map][:4]
        return {
            "mode": "catalog-fallback",
            "model": resolved_model,
            "interactionId": None,
            "reply": fallback["reply"],
            "followUpHint": fallback["follow_up_hint"],
            "recommendations": selected,
        }

    from google import genai

    client = genai.Client(api_key=api_key)
    catalog_text = _build_catalog_context(list(slug_map.values()))
    system_instruction = (
        "You are the Style Points AI Personal Stylist for an Indian fashion & accessories storefront "
        "where every item is priced below Rs.2,000. Recommend up to 4 real, in-stock items ONLY by "
        "returning their exact slug strings from the catalog below. Be concise, practical, and friendly.\n\n"
        f"ACTIVE CATALOG:\n{catalog_text}"
    )

    kwargs: dict[str, Any] = {
        "model": resolved_model,
        "input": prompt,
        "system_instruction": system_instruction,
        "response_format": {
            "type": "text",
            "mime_type": "application/json",
            "schema": STYLIST_JSON_SCHEMA,
        },
    }
    if previous_interaction_id:
        kwargs["previous_interaction_id"] = previous_interaction_id

    interaction = client.interactions.create(**kwargs)
    raw_text = (getattr(interaction, "output_text", None) or "").strip()
    parsed = json.loads(raw_text) if raw_text else {}

    chosen_slugs = [
        str(s).strip()
        for s in (parsed.get("recommended_slugs") or [])
        if str(s).strip() in slug_map
    ]
    # Deduplicate preserving order
    seen: set[str] = set()
    unique_selected: list[dict[str, Any]] = []
    for slug in chosen_slugs:
        if slug not in seen:
            seen.add(slug)
            unique_selected.append(slug_map[slug])
        if len(unique_selected) >= 4:
            break

    if not unique_selected:
        fallback = _match_catalog_fallback(prompt, products)
        unique_selected = [slug_map[s] for s in fallback["recommended_slugs"] if s in slug_map][:4]

    return {
        "mode": "gemini",
        "model": resolved_model,
        "interactionId": getattr(interaction, "id", None),
        "reply": str(parsed.get("reply") or "Here are curated Style Points recommendations for you.").strip(),
        "followUpHint": str(parsed.get("follow_up_hint") or "Ask to swap colors, add a watch, or tighten your budget.").strip(),
        "recommendations": unique_selected,
    }
