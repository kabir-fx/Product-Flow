from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

from app.routers import products, webhooks
app.include_router(products.router)
app.include_router(webhooks.router)

from fastapi.responses import FileResponse

@app.get("/")
async def read_root():
    return FileResponse("app/templates/index.html")
