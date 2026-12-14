from typing import Annotated, Literal
from mcp.server import MCPServer
from pydantic import Field
import bench

server = MCPServer("Bench supplies", log_level="WARNING")
Part = Literal["battery", "screen"]


@server.tool()
def catalog(part: Part) -> int:
    """Read the synthetic unit price in US cents."""
    return bench.price(part)


@server.tool()
def handbook(part: Part) -> str:
    """Return the one inspection rule for a part."""
    return bench.note(part)


# book-start calculate
@server.tool()
def subtotal(
    cents: Annotated[int, Field(strict=True, ge=1, le=50000)],
    count: Annotated[int, Field(strict=True, ge=1, le=5)],
) -> int:
    """Multiply a price in US cents by a whole quantity."""
    return bench.multiply(cents, count)
# book-end calculate


@server.resource("bench://guide/units")
def units() -> str:
    return "Catalog prices are per part in US cents."


@server.prompt()
def review() -> str:
    return "Compare the parts subtotal with the inspection rule. Flag missing costs."


if __name__ == "__main__":
    server.run(transport="stdio")
