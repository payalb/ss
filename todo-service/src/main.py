import os
from fastapi import FastAPI
from routers.todos import router as todos_router


def create_app() -> FastAPI:
    app = FastAPI(title="Todo Service", version="1.0.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(todos_router, prefix="/todos", tags=["todos"])
    return app


app = create_app()


