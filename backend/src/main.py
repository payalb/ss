from fastapi import FastAPI

app = FastAPI(
    title="Async Workflow Executor",
    version="1.0.0"
)

@app.get("/")
async def hello()->dict[str,str]:
    return {"message": "hello"}
