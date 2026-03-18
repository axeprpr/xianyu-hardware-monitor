from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.api.routes import categories, products, prices, listings, search, dashboard
from app.services.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting scheduler...")
    start_scheduler()
    yield
    logger.info("Stopping scheduler...")
    stop_scheduler()


app = FastAPI(
    title="闲鱼硬件价格监控 API",
    description="实时监控闲鱼二手硬件价格走势",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(categories.router, tags=["categories"])
app.include_router(products.router, tags=["products"])
app.include_router(prices.router, tags=["prices"])
app.include_router(listings.router, tags=["listings"])
app.include_router(search.router, tags=["search"])
app.include_router(dashboard.router, tags=["dashboard"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
