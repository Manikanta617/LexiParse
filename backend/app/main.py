"""LexiParse Backend — Taskmaster Autonomous AI Contract Analyst."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routers import contracts, query
from app.services import clickhouse_client

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize ClickHouse schema and baseline seeds if credentials are valid
    try:
        if settings.clickhouse_host:
            clickhouse_client.init_db()
            from app.services import seeder
            seeder.seed_portfolio_if_empty()
    except Exception as e:
        print(f"ClickHouse init note: {e}")
    yield

app = FastAPI(
    title="LexiParse",
    description="Autonomous AI Contract Analyst — Taskmaster Track",
    version="2.0.0",
    lifespan=lifespan
)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(contracts.router)
app.include_router(query.router)

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "service": "lexiparse-api",
        "track": "Taskmaster",
        "model": settings.gemini_model,
        "autonomous_engine": "active"
    }

@app.get("/")
async def root():
    return {"message": "LexiParse Autonomous Contract Analyst API", "track": "Taskmaster"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=settings.app_env == "development")
