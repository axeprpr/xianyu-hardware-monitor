"""AI-powered product information extraction from listing titles.

Uses an OpenAI-compatible API to identify hardware models from
second-hand marketplace listing titles and match them to known products.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a hardware product identification expert. Your job is to analyze \
second-hand marketplace listing titles and match them to known hardware products.

Given a listing title, price, and a list of candidate products, determine:
1. Which product (if any) the listing is selling
2. The condition of the item (new / like_new / good / fair / poor / unknown)
3. Whether the listing is a bundle (multiple items sold together)
4. Your confidence level (0.0 to 1.0)

Rules:
- Only match if you are confident the listing is selling the specific product
- Be wary of listings that mention a product only for comparison ("比xxx强")
- Bundles (套装/套餐/整套/全套 with multiple distinct items) should be flagged
- If the title mentions a specific variant (e.g. 12GB vs 8GB), match accordingly
- Consider the price when judging confidence — extremely low prices may indicate \
  accessories or fakes, not the actual product
- Return null for product_id if no candidate matches well

Respond ONLY with valid JSON, no markdown fences or extra text.\
"""

USER_PROMPT_TEMPLATE = """\
Listing title: {title}
Listing price: ¥{price_yuan}

Candidate products:
{candidates_text}

Respond with JSON:
{{
  "product_id": <int or null>,
  "condition": "<new|like_new|good|fair|poor|unknown>",
  "is_bundle": <true|false>,
  "confidence": <float 0.0-1.0>,
  "reasoning": "<brief explanation>"
}}\
"""


@dataclass
class ExtractionResult:
    """Result of AI product extraction."""

    product_id: int | None
    condition: str
    is_bundle: bool
    confidence: float
    reasoning: str


async def extract_product_info(
    title: str,
    price: int,
    candidate_products: list[dict],
) -> ExtractionResult | None:
    """Extract product information from a listing title using AI.

    Args:
        title: The listing title text.
        price: Price in fen (cents).
        candidate_products: List of dicts with keys: id, brand, model, series.

    Returns:
        ExtractionResult if a match is found with confidence > 0.8, else None.
    """
    settings = get_settings()

    if not settings.OPENAI_API_KEY:
        logger.warning("OPENAI_API_KEY not configured, skipping AI extraction")
        return None

    if not candidate_products:
        logger.debug("No candidate products provided for title: %s", title)
        return None

    price_yuan = price / 100.0

    candidates_text = "\n".join(
        f"  ID={p['id']}: {p['brand']} {p['model']}"
        + (f" ({p['series']})" if p.get("series") else "")
        + (f" ref_price=¥{p['reference_price'] / 100:.0f}" if p.get("reference_price") else "")
        for p in candidate_products
    )

    user_prompt = USER_PROMPT_TEMPLATE.format(
        title=title,
        price_yuan=f"{price_yuan:.2f}",
        candidates_text=candidates_text,
    )

    api_url = f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.OPENAI_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 256,
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(api_url, headers=headers, json=payload)
            response.raise_for_status()

        data = response.json()
        content = data["choices"][0]["message"]["content"].strip()

        # Strip markdown fences if present
        if content.startswith("```"):
            content = content.split("\n", 1)[1] if "\n" in content else content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

        result = json.loads(content)

        confidence = float(result.get("confidence", 0.0))
        product_id = result.get("product_id")
        condition = result.get("condition", "unknown")
        is_bundle = bool(result.get("is_bundle", False))
        reasoning = result.get("reasoning", "")

        if confidence < 0.8:
            logger.debug(
                "Low confidence %.2f for title '%s', skipping match",
                confidence,
                title[:60],
            )
            return None

        if product_id is None:
            logger.debug("AI returned no product match for title: %s", title[:60])
            return None

        # Validate product_id is in candidates
        valid_ids = {p["id"] for p in candidate_products}
        if product_id not in valid_ids:
            logger.warning(
                "AI returned invalid product_id %s not in candidates for: %s",
                product_id,
                title[:60],
            )
            return None

        logger.info(
            "Matched '%s' -> product_id=%d (confidence=%.2f, condition=%s)",
            title[:50],
            product_id,
            confidence,
            condition,
        )

        return ExtractionResult(
            product_id=product_id,
            condition=condition,
            is_bundle=is_bundle,
            confidence=confidence,
            reasoning=reasoning,
        )

    except httpx.HTTPStatusError as exc:
        logger.error(
            "AI API HTTP error %d: %s",
            exc.response.status_code,
            exc.response.text[:200],
        )
        return None
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse AI response as JSON: %s", exc)
        return None
    except Exception:
        logger.exception("Unexpected error during AI extraction for: %s", title[:60])
        return None
