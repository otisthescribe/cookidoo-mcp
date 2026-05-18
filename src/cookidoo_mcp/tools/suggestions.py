"""Suggestion tools for the Cookidoo MCP server."""

from __future__ import annotations

import logging
from dataclasses import asdict

from mcp.server.fastmcp import Context, FastMCP

logger = logging.getLogger(__name__)


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def suggest_recipes_from_ingredients(
        available_ingredients: list[str],
        collection_ids: list[str] | None = None,
        max_results: int = 10,
        ctx: Context = None,  # type: ignore[assignment]
    ) -> list[dict]:
        """Suggest recipes based on ingredients you have available.

        Browses your Cookidoo collections to find recipes, then ranks them
        by how many of your available ingredients they require.

        Parameters:
        - available_ingredients: List of ingredient names you have (e.g., ["chicken", "rice", "onion"])
        - collection_ids: Optional list of collection IDs to search in. If not provided, searches all custom collections.
        - max_results: Maximum number of recipes to return (default 10).

        Returns recipes sorted by match score (highest first), including
        the matching and missing ingredients.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo

        recipe_ids: list[str] = []
        if collection_ids:
            collections_to_search = collection_ids
        else:
            _, pages = await cookidoo.count_custom_collections()
            all_collections = []
            for page in range(pages):
                all_collections.extend(await cookidoo.get_custom_collections(page))
            collections_to_search = [c.id for c in all_collections]

        for cid in collections_to_search:
            try:
                managed_collections = await cookidoo.get_managed_collections(0)
                for mc in managed_collections:
                    if mc.id == cid:
                        for chapter in mc.chapters:
                            recipe_ids.extend(r.id for r in chapter.recipes)
                        break
                else:
                    custom_collections = await cookidoo.get_custom_collections(0)
                    for cc in custom_collections:
                        if cc.id == cid:
                            for chapter in cc.chapters:
                                recipe_ids.extend(r.id for r in chapter.recipes)
                            break
            except Exception:
                logger.warning("Failed to load collection %s", cid, exc_info=True)

        recipe_ids = list(dict.fromkeys(recipe_ids))

        available_lower = {ing.lower().strip() for ing in available_ingredients}
        scored_recipes = []

        for rid in recipe_ids:
            try:
                details = await cookidoo.get_recipe_details(rid)
            except Exception:
                logger.warning("Failed to load recipe %s", rid, exc_info=True)
                continue

            recipe_ingredients = [ing.name.lower().strip() for ing in details.ingredients]
            matching = [
                ing
                for ing in recipe_ingredients
                if any(avail in ing or ing in avail for avail in available_lower)
            ]
            missing = [ing for ing in recipe_ingredients if ing not in matching]

            if not matching:
                continue

            score = len(matching) / max(len(recipe_ingredients), 1)

            scored_recipes.append(
                {
                    "recipe": asdict(details),
                    "score": round(score, 2),
                    "matching_ingredients": matching,
                    "missing_ingredients": missing,
                    "total_ingredients": len(recipe_ingredients),
                }
            )

        scored_recipes.sort(key=lambda r: r["score"], reverse=True)
        return scored_recipes[:max_results]
