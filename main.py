from fastapi import FastAPI
from routers.media import router


app = FastAPI()

@app.get("/")
async def ready():
    return {"ready"}


app.include_router(router, prefix="/mediafiles")