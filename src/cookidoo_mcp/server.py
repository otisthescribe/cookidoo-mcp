"""Cookidoo MCP Server entry point."""

from mcp.server.fastmcp import FastMCP

from cookidoo_mcp.client import cookidoo_lifespan
from cookidoo_mcp.tools import account, calendar, collections, recipes, search, shopping, suggestions

mcp = FastMCP(
    "cookidoo",
    lifespan=cookidoo_lifespan,
)

search.register(mcp)
recipes.register(mcp)
collections.register(mcp)
calendar.register(mcp)
shopping.register(mcp)
account.register(mcp)
suggestions.register(mcp)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
