from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from bloca_ml.core.config import get_settings
from bloca_ml.services.strength import StrengthModel
from bloca_ml.services.surface import SurfaceModel
from bloca_ml.services.utils import (
    HFFileDownloader,
    JoblibModelLoader,
    TFLiteModelLoader,
)


def _startup_models(app: FastAPI) -> None:
    settings = get_settings()
    downloader = HFFileDownloader(
        repo_id=settings.hf_repo_id,
        repo_revision=settings.hf_repo_revision,
        model_directory=settings.models_directory,
    )

    app.state.strength_model = None
    app.state.surface_model = None

    try:
        rf = JoblibModelLoader(
            downloader=downloader, filename=settings.strength_filename
        ).load()

        app.state.strength_model = StrengthModel(
            model=rf, model_version=settings.hf_repo_revision
        )
    except Exception as exc:
        logger.error(f"Failed to load strength model: {exc}")
        raise RuntimeError(f"Failed to load strength model: {exc}") from exc

    try:
        interpreter = TFLiteModelLoader(
            downloader=downloader, filename=settings.surface_filename
        ).load()

        app.state.surface_model = SurfaceModel(
            model=interpreter, model_version=settings.hf_repo_revision
        )
    except Exception as exc:
        logger.error(f"Failed to load surface model: {exc}")
        raise RuntimeError(f"Failed to load surface model: {exc}") from exc


def _shutdown_models(app: FastAPI) -> None:
    app.state.strength_model = None
    app.state.surface_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Running app startup handler.")
    _startup_models(app)
    yield
    logger.info("Running app shutdown handler.")
    _shutdown_models(app)
