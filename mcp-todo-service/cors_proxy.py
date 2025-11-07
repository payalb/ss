"""
CORS proxy for MCP server
Adds CORS headers to MCP streamable-http responses
"""
import os
import aiohttp
import asyncio
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.responses import Response, StreamingResponse
from starlette.middleware.cors import CORSMiddleware
import uvicorn


async def proxy_mcp(request):
    """Proxy requests to MCP with CORS headers"""
    # MCP runs on 8765, proxy runs on a different port
    mcp_url = "http://localhost:8765/mcp"
    
    # Handle OPTIONS (preflight)
    if request.method == "OPTIONS":
        return Response(
            "",
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Expose-Headers": "*",
            },
        )
    
    # Proxy other requests
    try:
        async with aiohttp.ClientSession() as session:
            # Prepare the request
            url = mcp_url
            if request.query_string:
                url += f"?{request.query_string.decode()}"
            
            body = await request.body()
            
            # Make the request to MCP
            async with session.request(
                request.method,
                url,
                data=body if body else None,
                headers={k: v for k, v in request.headers.items() if k.lower() not in ["host", "connection"]},
            ) as resp:
                # Read response and add CORS headers
                response_body = await resp.read()
                
                headers = {
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                    "Access-Control-Expose-Headers": "*",
                }
                
                # Copy original response headers
                for k, v in resp.headers.items():
                    if k.lower() not in ["access-control-allow-origin", "access-control-allow-methods"]:
                        headers[k] = v
                
                return Response(
                    content=response_body,
                    status_code=resp.status,
                    headers=headers,
                )
    except Exception as e:
        return Response(
            content=f"Proxy error: {str(e)}",
            status_code=502,
            headers={
                "Access-Control-Allow-Origin": "*",
            },
        )


async def proxy_mcp_stream(request):
    """Proxy streaming requests (SSE)"""
    mcp_url = "http://localhost:8765/mcp"
    
    if request.method == "OPTIONS":
        return Response(
            "",
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*",
            },
        )
    
    # For streaming, we need to handle it differently
    async def stream_generator():
        try:
            async with aiohttp.ClientSession() as session:
                url = mcp_url
                if request.query_string:
                    url += f"?{request.query_string.decode()}"
                
                body = await request.body()
                
                async with session.request(
                    request.method,
                    url,
                    data=body if body else None,
                    headers={k: v for k, v in request.headers.items() if k.lower() not in ["host"]},
                ) as resp:
                    async for chunk in resp.content.iter_chunked(8192):
                        yield chunk
        except Exception as e:
            yield f"error: {str(e)}".encode()
    
    return StreamingResponse(
        stream_generator(),
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Expose-Headers": "*",
        },
    )


# Create Starlette app
app = Starlette(
    routes=[
        Route("/mcp", proxy_mcp, methods=["GET", "POST", "OPTIONS"]),
    ]
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


if __name__ == "__main__":
    # Run proxy on port 8766
    port = int(os.getenv("CORS_PROXY_PORT", "8766"))
    print(f"CORS proxy running on http://localhost:{port}")
    print(f"MCP server should run on http://localhost:8765")
    print(f"Connect MCP Inspector to: http://localhost:{port}/mcp")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
