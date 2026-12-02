from pydantic import BaseModel, ConfigDict


class StrengthPredictionResult(BaseModel):
    model_config = ConfigDict(extra="ignore")

    strength_mpa: float
    model_version: str


class SurfacePredictionResult(BaseModel):
    model_config = ConfigDict(extra="ignore")

    surface_ok: bool
    score: float
    model_version: str
