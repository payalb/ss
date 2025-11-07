"""
Simple CORS proxy for MCP service.
Forwards requests from MCP Inspector to the MCP service with CORS headers added.
"""
import os
import httpx
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.responses import StreamingResponse, Response
from starlette.websockets import WebSocket
import asyncio

# MCP backend URL
MCP_BACKEND = os.getenv("MCP_BACKEND", "http://localhost:8765")

app = Starlette()

# Add CORS middleware FIRST - this is critical
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

async def proxy_get(request):
    """Proxy GET requests to MCP backend"""
    url = f"{MCP_BACKEND}{request.url.path}"
    if request.url.query:
        url += f"?{request.url.query}"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=request.headers)
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.headers.get("content-type"),
            )
        except Exception as e:
            return Response(f"Error: {str(e)}", status_code=500)

async def proxy_post(request):
    """Proxy POST requests to MCP backend"""
    url = f"{MCP_BACKEND}{request.url.path}"
    if request.url.query:
        url += f"?{request.url.query}"
    
    body = await request.body()
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, content=body, headers=request.headers)
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.headers.get("content-type"),
            )
        except Exception as e:
            return Response(f"Error: {str(e)}", status_code=500)

async def proxy_options(request):
    """Handle CORS preflight requests"""
    return Response(status_code=200)

# Add routes
routes = [
    Route("/sse", proxy_get, methods=["GET"]),
    Route("/sse", proxy_options, methods=["OPTIONS"]),
    Route("/mcp", proxy_post, methods=["POST"]),
    Route("/mcp", proxy_options, methods=["OPTIONS"]),
    Route("/{path:path}", proxy_get, methods=["GET"]),
    Route("/{path:path}", proxy_post, methods=["POST"]),
    Route("/{path:path}", proxy_options, methods=["OPTIONS"]),
]

app = Starlette(routes=routes)

# Re-add CORS middleware after routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("PROXY_HOST", "0.0.0.0")
    port = int(os.getenv("PROXY_PORT", "9765"))
    uvicorn.run(app, host=host, port=port)
