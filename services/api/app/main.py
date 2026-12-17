from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .domains.incidents.router import router as incidents_router

settings = get_settings()

app = FastAPI(title="Brasaland API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

app.include_router(incidents_router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
