"""Calendar tools for the Cookidoo MCP server."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date

from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_calendar_week(
        year: int, month: int, day: int, ctx: Context
    ) -> list[dict]:
        """Get recipes planned for a calendar week.

        Provide any date (year, month, day) and the API returns all recipes
        planned for that entire week (Monday to Sunday).
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        target_date = date(year, month, day)
        days = await cookidoo.get_recipes_in_calendar_week(target_date)
        return [asdict(d) for d in days]

    @mcp.tool()
    async def add_recipes_to_calendar(
        year: int, month: int, day: int, recipe_ids: list[str], ctx: Context
    ) -> dict:
        """Add one or more recipes to a specific date in the calendar.

        Provide the target date and a list of recipe IDs. Returns the
        updated calendar day.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        target_date = date(year, month, day)
        calendar_day = await cookidoo.add_recipes_to_calendar(target_date, recipe_ids)
        return asdict(calendar_day)

    @mcp.tool()
    async def remove_recipe_from_calendar(
        year: int, month: int, day: int, recipe_id: str, ctx: Context
    ) -> dict:
        """Remove a recipe from a specific date in the calendar.

        Returns the updated calendar day.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        target_date = date(year, month, day)
        calendar_day = await cookidoo.remove_recipe_from_calendar(
            target_date, recipe_id
        )
        return asdict(calendar_day)

    @mcp.tool()
    async def add_custom_recipes_to_calendar(
        year: int, month: int, day: int, recipe_ids: list[str], ctx: Context
    ) -> dict:
        """Add custom recipes to a specific date in the calendar.

        Works like add_recipes_to_calendar but for user-created custom recipes.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        target_date = date(year, month, day)
        calendar_day = await cookidoo.add_custom_recipes_to_calendar(
            target_date, recipe_ids
        )
        return asdict(calendar_day)

    @mcp.tool()
    async def remove_custom_recipe_from_calendar(
        year: int, month: int, day: int, recipe_id: str, ctx: Context
    ) -> dict:
        """Remove a custom recipe from a specific date in the calendar.

        Returns the updated calendar day.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        target_date = date(year, month, day)
        calendar_day = await cookidoo.remove_custom_recipe_from_calendar(
            target_date, recipe_id
        )
        return asdict(calendar_day)
