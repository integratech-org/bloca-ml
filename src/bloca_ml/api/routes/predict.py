from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool

from bloca_ml.core.security import api_key_auth
from bloca_ml.models.payload import StrengthPredictionPayload, SurfacePredictionPayload
from bloca_ml.models.prediction import StrengthPredictionResult, SurfacePredictionResult
from bloca_ml.services.strength import StrengthModel
from bloca_ml.services.surface import SurfaceModel

router = APIRouter(
    prefix="/predict", tags=["predict"], dependencies=[Depends(api_key_auth)]
)


@router.post("/strength/")
def predict_strength(
    request: Request, payload: StrengthPredictionPayload
) -> StrengthPredictionResult:
    model: StrengthModel = request.app.state.strength_model
    try:
        return model.predict(payload)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/surface/")
async def predict_surface(
    request: Request, file: UploadFile
) -> SurfacePredictionResult:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="No file uploaded")

    model: SurfaceModel = request.app.state.surface_model
    try:
        return await run_in_threadpool(
            model.predict, SurfacePredictionPayload(image=content)
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
