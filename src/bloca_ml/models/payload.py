from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class PhaseEnum(StrEnum):
    heating = "heating"
    compression = "compression"
    cooling = "cooling"


class Telemetry(BaseModel):
    model_config = ConfigDict(extra="ignore")

    seq: int = Field(ge=0)
    phase: PhaseEnum
    phase_elapsed_s: int = Field(ge=0)
    temp_c: float
    power_kw: float
    pressure_psi: float
    height_cm: float


class StrengthPredictionPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    ldpe_pct: float = Field(ge=0, le=100)
    readings: list[Telemetry] = Field(min_length=1)


class SurfacePredictionPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    image: bytes = Field(min_length=1)
