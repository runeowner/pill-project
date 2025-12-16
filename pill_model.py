import os
import numpy as np
from ultralytics import YOLO

DEFAULT_MODEL_PATH = os.getenv(
    "PILL_MODEL_PATH",
    "/app/best.pt"
)

class PillClassifier:
    def __init__(self, model_path=None):
        path = model_path or DEFAULT_MODEL_PATH
        self.model = YOLO(path)

    def predict(self, image_path: str):
        results = self.model(image_path)

        if not results:
            return "", float("nan")

        r = results[0]

        if r.probs is None:
            return "", float("nan")

        probs_tensor = r.probs.data if hasattr(r.probs, "data") else r.probs
        probs = probs_tensor.cpu().numpy()

        pred_idx = int(np.argmax(probs))
        confidence = float(probs[pred_idx])

        class_name = self.model.names[pred_idx]
        predicted_code = str(class_name).strip()

        return predicted_code, confidence


    def predict_top3(self, image_path: str, top_k=3):
        """
        YOLO top-k(class) 예측을 반환.
        return: (class_names, confidences)
        예: (["37990", "40720", "41170"], [0.83, 0.12, 0.03])
        """
        results = self.model(image_path)

        if not results:
            return [], []

        r = results[0]

        if r.probs is None:
            return [], []

        probs_tensor = r.probs.data if hasattr(r.probs, "data") else r.probs
        probs = probs_tensor.cpu().numpy()

        top_k = min(top_k, len(probs))
        top_indices = probs.argsort()[-top_k:][::-1]
        top_conf = probs[top_indices]

        class_names = [str(self.model.names[idx]).strip() for idx in top_indices]

        return class_names, top_conf.tolist()
