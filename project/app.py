from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from project.config import get_settings
from project.core.scheduler import create_scheduler, schedule_reports
from project.routes.telegram_webhook import router as telegram_router
from project.utils.logger import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()

    app = FastAPI(title="Personal AI Secretary", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    scheduler = create_scheduler(settings.timezone)
    schedule_reports(scheduler)

    @app.on_event("startup")
    async def _on_startup() -> None:
        scheduler.start()

    @app.on_event("shutdown")
    async def _on_shutdown() -> None:
        scheduler.shutdown(wait=False)

    app.include_router(telegram_router, prefix="/telegram")
    return app


app = create_app()
