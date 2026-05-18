"""Account tools for the Cookidoo MCP server."""

from __future__ import annotations

from dataclasses import asdict

from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_user_info(ctx: Context) -> dict:
        """Get the current user's Cookidoo profile information.

        Returns username, description, and profile picture URL.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        info = await cookidoo.get_user_info()
        return asdict(info)

    @mcp.tool()
    async def get_active_subscription(ctx: Context) -> dict | str:
        """Check the current Cookidoo subscription status.

        Returns subscription details including type, status, expiry date,
        and subscription level. Returns a message if no active subscription.
        """
        cookidoo = ctx.request_context.lifespan_context.cookidoo
        sub = await cookidoo.get_active_subscription()
        if sub is None:
            return "No active subscription found."
        return asdict(sub)
