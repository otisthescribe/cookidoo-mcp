"""Recipe tools for the Cookidoo MCP server."""

from __future__ import annotations

from dataclasses import asdict

from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_recipe_details(recipe_id: str, ctx: Context) -> dict:
        """Get full details for a Cookidoo recipe.

        Returns ingredients, steps, nutrition, difficulty, time, categories,
        and collections for the given recipe ID.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        details = await cookidoo.get_recipe_details(recipe_id)
        return asdict(details)

    @mcp.tool()
    async def get_custom_recipe(recipe_id: str, ctx: Context) -> dict:
        """Get a user-created custom recipe by ID.

        Returns the custom recipe with its ingredients, instructions, tools,
        serving size, and timing information.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        recipe = await cookidoo.get_custom_recipe(recipe_id)
        return asdict(recipe)

    @mcp.tool()
    async def add_custom_recipe_from(
        recipe_id: str, serving_size: int, ctx: Context
    ) -> dict:
        """Copy an existing Cookidoo recipe as a custom recipe.

        Creates a personal copy of the recipe that can be modified.
        The serving_size sets the desired number of servings.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        recipe = await cookidoo.add_custom_recipe_from(recipe_id, serving_size)
        return asdict(recipe)

    @mcp.tool()
    async def remove_custom_recipe(recipe_id: str, ctx: Context) -> str:
        """Delete a custom recipe by ID."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_custom_recipe(recipe_id)
        return f"Custom recipe {recipe_id} removed."
