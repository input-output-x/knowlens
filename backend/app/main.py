import os
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.models.db import Base,engine
from app.routers.graphs import api

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield

app=FastAPI(title="KnowLens",lifespan=lifespan)
if origin := os.getenv("PUBLIC_ORIGIN"):
    app.add_middleware(CORSMiddleware, allow_origins=[origin],allow_methods=["GET","POST","PUT","DELETE"],allow_headers=["Content-Type","X-KnowLens-Session"])
app.include_router(api)
