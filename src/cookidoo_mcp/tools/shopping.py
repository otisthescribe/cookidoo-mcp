"""Shopping list tools for the Cookidoo MCP server."""

from __future__ import annotations

from dataclasses import asdict

from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_shopping_list_recipes(ctx: Context) -> list[dict]:
        """Get all recipes currently on the shopping list.

        Returns recipe names, IDs, ingredients, and image URLs.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        recipes = await cookidoo.get_shopping_list_recipes()
        return [asdict(r) for r in recipes]

    @mcp.tool()
    async def get_ingredient_items(ctx: Context) -> list[dict]:
        """Get all ingredient items on the shopping list.

        Each item includes name, description (quantity/unit), and
        whether it has been checked off (is_owned).
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        items = await cookidoo.get_ingredient_items()
        return [asdict(i) for i in items]

    @mcp.tool()
    async def add_ingredients_for_recipes(
        recipe_ids: list[str], ctx: Context
    ) -> list[dict]:
        """Add ingredient items for one or more recipes to the shopping list.

        Provide a list of recipe IDs. Returns the newly added ingredient items.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        items = await cookidoo.add_ingredient_items_for_recipes(recipe_ids)
        return [asdict(i) for i in items]

    @mcp.tool()
    async def remove_ingredients_for_recipes(
        recipe_ids: list[str], ctx: Context
    ) -> str:
        """Remove all ingredient items for the given recipes from the shopping list."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_ingredient_items_for_recipes(recipe_ids)
        return f"Ingredients for {len(recipe_ids)} recipe(s) removed."

    @mcp.tool()
    async def add_ingredients_for_custom_recipes(
        recipe_ids: list[str], ctx: Context
    ) -> list[dict]:
        """Add ingredient items for custom recipes to the shopping list.

        Works like add_ingredients_for_recipes but for user-created custom recipes.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        items = await cookidoo.add_ingredient_items_for_custom_recipes(recipe_ids)
        return [asdict(i) for i in items]

    @mcp.tool()
    async def remove_ingredients_for_custom_recipes(
        recipe_ids: list[str], ctx: Context
    ) -> str:
        """Remove ingredient items for custom recipes from the shopping list."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_ingredient_items_for_custom_recipes(recipe_ids)
        return f"Ingredients for {len(recipe_ids)} custom recipe(s) removed."

    @mcp.tool()
    async def edit_ingredient_items_ownership(
        item_ids: list[str], is_owned: bool, ctx: Context
    ) -> list[dict]:
        """Check or uncheck ingredient items on the shopping list.

        Set is_owned=true to mark items as bought/checked, false to uncheck.
        Provide a list of ingredient item IDs.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        from cookidoo_api import CookidooIngredientItem

        items = [
            CookidooIngredientItem(id=iid, name="", is_owned=is_owned, description="")
            for iid in item_ids
        ]
        result = await cookidoo.edit_ingredient_items_ownership(items)
        return [asdict(i) for i in result]

    @mcp.tool()
    async def get_additional_items(ctx: Context) -> list[dict]:
        """Get manually added items on the shopping list.

        These are custom items not tied to any recipe (e.g., "paper towels").
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        items = await cookidoo.get_additional_items()
        return [asdict(i) for i in items]

    @mcp.tool()
    async def add_additional_items(names: list[str], ctx: Context) -> list[dict]:
        """Add custom items to the shopping list by name.

        Items are created unchecked by default.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        items = await cookidoo.add_additional_items(names)
        return [asdict(i) for i in items]

    @mcp.tool()
    async def edit_additional_items(
        items: list[dict], ctx: Context
    ) -> list[dict]:
        """Rename additional items on the shopping list.

        Provide a list of objects with 'id' and 'name' keys.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        from cookidoo_api import CookidooAdditionalItem

        api_items = [
            CookidooAdditionalItem(
                id=item["id"], name=item["name"], is_owned=item.get("is_owned", False)
            )
            for item in items
        ]
        result = await cookidoo.edit_additional_items(api_items)
        return [asdict(i) for i in result]

    @mcp.tool()
    async def edit_additional_items_ownership(
        item_ids: list[str], is_owned: bool, ctx: Context
    ) -> list[dict]:
        """Check or uncheck additional items on the shopping list.

        Set is_owned=true to mark as bought/checked, false to uncheck.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        from cookidoo_api import CookidooAdditionalItem

        items = [
            CookidooAdditionalItem(id=iid, name="", is_owned=is_owned)
            for iid in item_ids
        ]
        result = await cookidoo.edit_additional_items_ownership(items)
        return [asdict(i) for i in result]

    @mcp.tool()
    async def remove_additional_items(item_ids: list[str], ctx: Context) -> str:
        """Remove additional items from the shopping list by their IDs."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_additional_items(item_ids)
        return f"{len(item_ids)} additional item(s) removed."

    @mcp.tool()
    async def clear_shopping_list(ctx: Context) -> str:
        """Clear the entire shopping list.

        Removes all recipes, ingredient items, and additional items.
        This action cannot be undone.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.clear_shopping_list()
        return "Shopping list cleared."
