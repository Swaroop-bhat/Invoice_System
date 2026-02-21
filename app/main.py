import logging
from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging, log_info
from app.api.routers import invoices, payments
from app.core.logging import log_info

setup_logging(settings.log_config)

app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(invoices.router)
app.include_router(payments.router)

@app.get("/health")
async def health_check():
    log_info("Health check requested")
    return {"status": "healthy"}

@app.on_event("startup")
async def startup_event():
    log_info(f"Starting {settings.app_name}")
    log_info(f"Server: {settings.server_host}:{settings.server_port}")
    log_info(f"Debug mode: {settings.debug}")

@app.on_event("shutdown")
async def shutdown_event():
    log_info("Application shutdown")
