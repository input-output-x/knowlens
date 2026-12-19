from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.models.db import Base,engine
from app.routers.graphs import api

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield

app=FastAPI(title="KnowLens",lifespan=lifespan)
app.include_router(api)
