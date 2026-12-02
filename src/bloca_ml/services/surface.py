import io
import threading

import numpy as np
from ai_edge_litert.interpreter import Interpreter
from loguru import logger
from PIL import Image

from bloca_ml.models.payload import SurfacePredictionPayload
from bloca_ml.models.prediction import SurfacePredictionResult

THRESHOLD = 0.5


class SurfaceModel:
    def __init__(self, model: Interpreter, model_version: str) -> None:
        self._model = model
        self._model_version = model_version
        self._lock = threading.Lock()
        self._input = model.get_input_details()[0]
        self._output = model.get_output_details()[0]

    def _pre_process(self, payload: SurfacePredictionPayload) -> np.ndarray:
        logger.debug("Pre-processing payload.")
        _, height, width, _ = self._input["shape"]

        image = Image.open(io.BytesIO(payload.image)).convert("RGB")
        image = image.resize((int(width), int(height)))
        arr = np.asarray(image)

        if self._input["dtype"] == np.float32:
            arr = arr.astype(np.float32) / 127.5 - 1.0
        else:
            arr = arr.astype(self._input["dtype"])

        return np.expand_dims(arr, axis=0)

    def _post_process(self, prediction: np.ndarray) -> SurfacePredictionResult:
        logger.debug("Post-processing prediction.")

        if self._output["dtype"] in (np.uint8, np.int8):
            scale, zero_point = self._output["quantization"]
            prediction = (prediction.astype(np.float32) - zero_point) * scale

        score = float(np.squeeze(prediction))

        return SurfacePredictionResult(
            surface_ok=score >= THRESHOLD,
            score=score,
            model_version=self._model_version,
        )

    def _predict(self, features: np.ndarray) -> np.ndarray:
        logger.debug("Predicting.")
        with self._lock:
            self._model.set_tensor(self._input["index"], features)
            self._model.invoke()
            return self._model.get_tensor(self._output["index"]).copy()

    def predict(self, payload: SurfacePredictionPayload) -> SurfacePredictionResult:
        features = self._pre_process(payload)
        output = self._predict(features)
        result = self._post_process(output)
        logger.info(
            f"Surface prediction: ok={result.surface_ok} score={result.score:.3f}"
        )
        return result
