"""Read-only MCP server exposing the synthetic maintenance dataset."""
from src.repository import database as repo

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:
    raise RuntimeError("Install MCP with `python -m pip install -r requirements.txt`.") from exc

mcp = FastMCP("GE Demo Maintenance Compliance Data")


@mcp.tool()
def list_aircraft() -> list[dict]:
    """List fictional aircraft identifiers and basic configuration."""
    return repo.list_aircraft()


@mcp.tool()
def get_aircraft_history(aircraft_id: str) -> dict:
    """Look up fictional aircraft, engine, parts and maintenance records."""
    return {"aircraft": repo.get_aircraft(aircraft_id), "engines": repo.get_engines(aircraft_id),
            "parts": repo.get_parts(aircraft_id), "maintenance": repo.get_maintenance_history(aircraft_id)}


@mcp.tool()
def search_bulletins(engine_model: str = "", part_number: str = "") -> list[dict]:
    """Find synthetic bulletin metadata by engine model or part number."""
    return [b for b in repo.get_bulletins() if engine_model in b["affected_engine_models"] or
            part_number in b["affected_parts"]]


@mcp.tool()
def lookup_part_serial(aircraft_id: str, part_number: str) -> list[dict]:
    """Look up installed synthetic part and serial-number values."""
    return [p for p in repo.get_parts(aircraft_id) if p["part_number"] == part_number]


def main():
    repo.initialize_database()
    mcp.run()


if __name__ == "__main__":
    main()
