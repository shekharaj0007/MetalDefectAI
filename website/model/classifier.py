"""Load trained model and run inference."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

from config import DEFECT_CLASSES, IMAGE_SIZE, MODEL_PATH


def build_model(num_classes: int) -> nn.Module:
    model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    return model


class DefectClassifier:
    def __init__(self) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model: nn.Module | None = None
        self.class_names: list[str] = DEFECT_CLASSES
        self.transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=3),
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])
        self._load()

    @property
    def is_ready(self) -> bool:
        return self.model is not None

    def _load(self) -> None:
        if not MODEL_PATH.exists():
            return
        checkpoint = torch.load(MODEL_PATH, map_location=self.device, weights_only=False)
        self.class_names = checkpoint.get("class_names", DEFECT_CLASSES)
        self.model = build_model(len(self.class_names))
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.model.to(self.device)
        self.model.eval()

    def predict(self, image: Image.Image) -> dict:
        if not self.is_ready:
            raise RuntimeError("Model not trained yet. Run: python -m model.train")

        if image.mode != "RGB":
            image = image.convert("RGB")

        tensor = self.transform(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0]

        top_prob, top_idx = probs.max(0)
        predictions = sorted(
            [
                {"class": self.class_names[i], "confidence": round(float(probs[i]) * 100, 2)}
                for i in range(len(self.class_names))
            ],
            key=lambda x: x["confidence"],
            reverse=True,
        )

        return {
            "predicted_class": self.class_names[int(top_idx)],
            "confidence": round(float(top_prob) * 100, 2),
            "all_predictions": predictions,
        }

    def predict_bytes(self, data: bytes) -> dict:
        image = Image.open(BytesIO(data))
        return self.predict(image)


_classifier: DefectClassifier | None = None


def get_classifier() -> DefectClassifier:
    global _classifier
    if _classifier is None:
        _classifier = DefectClassifier()
    return _classifier
