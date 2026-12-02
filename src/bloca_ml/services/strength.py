import pandas as pd
from loguru import logger

from bloca_ml.models.payload import PhaseEnum, StrengthPredictionPayload
from bloca_ml.models.prediction import StrengthPredictionResult

FEATURES = [
    "ldpe_pct",
    "temp_c",
    "power_kw",
    "pressure_psi",
    "height_cm",
    "heating_duration_s",
    "cooling_duration_s",
]


class StrengthModel:
    def __init__(self, model, model_version: str) -> None:
        self._model = model
        self._model_version = model_version

    def _pre_process(self, payload: StrengthPredictionPayload) -> pd.DataFrame:
        logger.debug("Pre-processing payload.")
        df = pd.DataFrame([r.model_dump() for r in payload.readings]).sort_values("seq")

        heat = df.loc[df["phase"] == PhaseEnum.heating]
        comp = df.loc[df["phase"] == PhaseEnum.compression]
        cool = df.loc[df["phase"] == PhaseEnum.cooling]

        if heat.empty or comp.empty or cool.empty:
            raise ValueError("Readings must include heating, compression and cooling")

        row = {
            "ldpe_pct": payload.ldpe_pct,
            "temp_c": heat["temp_c"].tail(10).mean(),
            "power_kw": heat["power_kw"].mean(),
            "pressure_psi": comp["pressure_psi"].max(),
            "height_cm": cool["height_cm"].mean(),
            "heating_duration_s": heat["phase_elapsed_s"].max(),
            "cooling_duration_s": cool["phase_elapsed_s"].max(),
        }

        return pd.DataFrame([row], columns=FEATURES)

    def _post_process(self, prediction: float) -> StrengthPredictionResult:
        logger.debug("Post-processing prediction.")
        return StrengthPredictionResult(
            strength_mpa=prediction,
            model_version=self._model_version,
        )

    def _predict(self, features: pd.DataFrame) -> float:
        logger.debug("Predicting.")
        return float(self._model.predict(features)[0])

    def predict(self, payload: StrengthPredictionPayload) -> StrengthPredictionResult:
        features = self._pre_process(payload)
        prediction = self._predict(features)
        result = self._post_process(prediction)
        logger.info(f"Strength prediction: {result.strength_mpa:.3f} MPa")
        return result
