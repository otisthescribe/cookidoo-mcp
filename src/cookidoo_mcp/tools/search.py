"""Search tools for the Cookidoo MCP server.

The cookidoo-api library does not expose search, but the endpoint exists
at /search/{language} on the Cookidoo API. We call it directly using
the authenticated session.
"""

from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP


SEARCH_PATH = "search/{language}"


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def search_recipes(
        query: str,
        limit: int = 10,
        ctx: Context = None,  # type: ignore[assignment]
    ) -> list[dict]:
        """Search the Cookidoo recipe library by keyword.

        Returns recipes matching the query, sorted by relevance.
        Each result includes: id, title, rating, total_time, and image URL.

        Parameters:
        - query: Search term (e.g., "quinoa", "kurczak", "zupa")
        - limit: Maximum number of results (default 10, max 50)
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        session = ctx.request_context.lifespan_context.session

        language = cookidoo._cfg.localization.language
        country_code = cookidoo._cfg.localization.country_code

        url = str(cookidoo.api_endpoint / SEARCH_PATH.format(language=language))
        params = {
            "query": query,
            "context": "recipes",
            "countries": country_code,
            "limit": str(min(limit, 50)),
        }

        async with session.get(
            url, headers=cookidoo._api_headers, params=params
        ) as r:
            r.raise_for_status()
            data = await r.json()

        results = []
        for item in data.get("data", []):
            results.append(
                {
                    "id": item["id"],
                    "name": item["title"],
                    "rating": item.get("rating"),
                    "number_of_ratings": item.get("numberOfRatings"),
                    "total_time": item.get("totalTime"),
                    "image": item.get("image", "").replace(
                        "{transformation}", "t_web_shared_recipe_221x240"
                    )
                    if item.get("image")
                    else None,
                }
            )
        return results
