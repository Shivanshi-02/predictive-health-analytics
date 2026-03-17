from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import analytics, chat, health, models, predict, search
from app.utils.logger import logger


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health.router)
    app.include_router(predict.router)
    app.include_router(analytics.router)
    app.include_router(models.router)
    app.include_router(search.router)
    app.include_router(chat.router)

    @app.on_event("startup")
    def on_startup() -> None:
        logger.info("Creating database tables if not present...")
        Base.metadata.create_all(bind=engine)
        logger.info("Startup complete.")

    return app


app = create_app()

