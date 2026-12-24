"""MatchHub FastAPI Application Entrypoint."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api import auth, dorm, entities, internship, matching, statistics
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.services.seed import seed_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("matchhub")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    if settings.AUTO_SEED:
        db = SessionLocal()
        try:
            seed_database(db)
            logger.info("Seed check completed.")
        finally:
            db.close()
    yield
    logger.info("MatchHub API shutting down.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "MatchHub – Nền tảng hỗ trợ ghép cặp thực tập và phân phòng ký túc xá tối ưu "
        "(Bài tập lớn Toán rời rạc – Đề tài 23)."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(_request: Request, exc: IntegrityError):
    logger.warning("Database integrity error: %s", exc.orig)
    return JSONResponse(
        status_code=400,
        content={"detail": "Dữ liệu vi phạm ràng buộc toàn vẹn cơ sở dữ liệu."},
    )


@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "ok",
        "database_driver": engine.dialect.name,
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy", "database": engine.dialect.name}


api_prefix = settings.API_PREFIX
app.include_router(auth.router, prefix=api_prefix)
app.include_router(entities.router, prefix=api_prefix)
app.include_router(internship.router, prefix=api_prefix)
app.include_router(matching.router, prefix=api_prefix)
app.include_router(dorm.router, prefix=api_prefix)
app.include_router(statistics.router, prefix=api_prefix)
