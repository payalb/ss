import os
from typing import Any, Dict, List, Optional

import httpx
from mcp.server.fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import Response
from starlette.routing import Mount
import uvicorn

# Server name (shows up in MCP clients)
MCP_PORT = int(os.getenv("MCP_PORT", "8765"))
mcp = FastMCP("todo-mcp-remote", host="0.0.0.0", port=MCP_PORT)

# Upstream Todo service base URL
API_BASE = os.getenv("TODO_BASE_URL", "http://todo-service:8000").rstrip("/")

HTTP_TIMEOUT = httpx.Timeout(10.0, read=20.0, write=10.0, connect=5.0)
HTTP_LIMITS = httpx.Limits(max_connections=20, max_keepalive_connections=10)


def _u(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    return f"{API_BASE}{path}"


async def _req(method: str, path: str, *, json: Any = None) -> Any:
    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, limits=HTTP_LIMITS) as client:
            r = await client.request(method, _u(path), json=json)
            # Surface upstream errors with body
            if r.status_code >= 400:
                try:
                    body = r.json()
                except Exception:
                    body = r.text
                raise RuntimeError(f"Upstream {r.status_code}: {body}")
            if r.status_code == 204:
                return None
            return r.json()
    except httpx.TimeoutException as e:
        raise RuntimeError(f"Todo API timeout: {e}")
    except httpx.RequestError as e:
        raise RuntimeError(f"Todo API network error: {e}")


# --------- Tools (map 1:1 to your OpenAPI) ---------

@mcp.tool()
async def health() -> Dict[str, str]:
    """GET /health — returns service health map"""
    data = await _req("GET", "/health")
    return data if isinstance(data, dict) else {"raw": str(data)}


@mcp.tool()
async def list_todos() -> List[Dict[str, Any]]:
    """GET /todos/ — list all todos"""
    data = await _req("GET", "/todos/")
    if not isinstance(data, list):
        raise RuntimeError("Expected a list from /todos/")
    return data


@mcp.tool()
async def create_todo(
    title: str,
    description: Optional[str] = None,
    completed: bool = False,
) -> Dict[str, Any]:
    """POST /todos/ — create a todo"""
    payload = {"title": title, "description": description, "completed": completed}
    return await _req("POST", "/todos/", json=payload)


@mcp.tool()
async def get_todo(todo_id: int) -> Dict[str, Any]:
    """GET /todos/{todo_id} — fetch a single todo"""
    return await _req("GET", f"/todos/{todo_id}")


@mcp.tool()
async def update_todo(
    todo_id: int,
    title: Optional[Optional[str]] = None,
    description: Optional[Optional[str]] = None,
    completed: Optional[Optional[bool]] = None,
) -> Dict[str, Any]:
    """PUT /todos/{todo_id} — update fields; values can be null"""
    payload: Dict[str, Any] = {}
    # include only provided keys; values may be None
    if "title" in locals():
        payload["title"] = title
    if "description" in locals():
        payload["description"] = description
    if "completed" in locals():
        payload["completed"] = completed
    return await _req("PUT", f"/todos/{todo_id}", json=payload)

@mcp.tool()
async def complete_todo(todo_id: int) -> Dict[str, str]:
    """PUT /todos/{todo_id}/complete — complete a todo"""
    await _req("PUT", f"/todos/{todo_id}/complete")
    return {"status": "completed"}

@mcp.tool()
async def update_todo_description(todo_id: int, description: str) -> Dict[str, str]:
    """PUT /todos/{todo_id}/description — update the description of a todo"""
    await _req("PUT", f"/todos/{todo_id}/description", json={"description": description})
    return {"status": "description updated"}

@mcp.tool()
async def update_todo_title(todo_id: int, title: str) -> Dict[str, str]:
    """PUT /todos/{todo_id}/title — update the title of a todo"""
    await _req("PUT", f"/todos/{todo_id}/title", json={"title": title})
    return {"status": "title updated"}

@mcp.tool()
async def delete_todo(todo_id: int) -> Dict[str, str]:
    """DELETE /todos/{todo_id} — delete a todo"""
    await _req("DELETE", f"/todos/{todo_id}")
    return {"status": "deleted"}


if __name__ == "__main__":
    # Use SSE transport
    mcp.run(transport="sse")





