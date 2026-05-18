"""Collection tools for the Cookidoo MCP server."""

from __future__ import annotations

from dataclasses import asdict

from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_managed_collections(page: int, ctx: Context) -> dict:
        """List Cookidoo-curated collections.

        Returns the collections for the given page (0-indexed) along with
        total count and number of pages.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        total, pages = await cookidoo.count_managed_collections()
        collections = await cookidoo.get_managed_collections(page)
        return {
            "total": total,
            "pages": pages,
            "page": page,
            "collections": [asdict(c) for c in collections],
        }

    @mcp.tool()
    async def add_managed_collection(collection_id: str, ctx: Context) -> dict:
        """Subscribe to a Cookidoo-curated collection by ID.

        Adds the collection to your library so its recipes appear
        in your collections.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        collection = await cookidoo.add_managed_collection(collection_id)
        return asdict(collection)

    @mcp.tool()
    async def remove_managed_collection(collection_id: str, ctx: Context) -> str:
        """Unsubscribe from a Cookidoo-curated collection."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_managed_collection(collection_id)
        return f"Managed collection {collection_id} removed."

    @mcp.tool()
    async def get_custom_collections(page: int, ctx: Context) -> dict:
        """List user-created custom collections.

        Returns the collections for the given page (0-indexed) along with
        total count and number of pages.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        total, pages = await cookidoo.count_custom_collections()
        collections = await cookidoo.get_custom_collections(page)
        return {
            "total": total,
            "pages": pages,
            "page": page,
            "collections": [asdict(c) for c in collections],
        }

    @mcp.tool()
    async def add_custom_collection(name: str, ctx: Context) -> dict:
        """Create a new custom collection with the given name."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        collection = await cookidoo.add_custom_collection(name)
        return asdict(collection)

    @mcp.tool()
    async def remove_custom_collection(collection_id: str, ctx: Context) -> str:
        """Delete a custom collection by ID."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        await cookidoo.remove_custom_collection(collection_id)
        return f"Custom collection {collection_id} removed."

    @mcp.tool()
    async def add_recipes_to_custom_collection(
        collection_id: str, recipe_ids: list[str], ctx: Context
    ) -> dict:
        """Add one or more recipes to a custom collection.

        Provide the collection ID and a list of recipe IDs to add.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        collection = await cookidoo.add_recipes_to_custom_collection(
            collection_id, recipe_ids
        )
        return asdict(collection)

    @mcp.tool()
    async def remove_recipe_from_custom_collection(
        collection_id: str, recipe_id: str, ctx: Context
    ) -> dict:
        """Remove a recipe from a custom collection."""
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        collection = await cookidoo.remove_recipe_from_custom_collection(
            collection_id, recipe_id
        )
        return asdict(collection)
