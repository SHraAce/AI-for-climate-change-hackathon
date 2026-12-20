import os
import io
from typing import Optional

from PIL import Image, UnidentifiedImageError

from backend.schemas.contracts import DataProvenance, DiseaseResult

MAX_IMAGE_PIXELS = 20_000_000
SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


class InvalidImageError(ValueError):
    pass


class ComputerVisionModule:
    def __init__(self, model_path: Optional[str] = None, class_names: Optional[list[str]] = None):
        self.model_path = model_path or os.getenv("CV_MODEL_PATH", "")
        env_class_names = os.getenv("CV_CLASS_NAMES", "")
        self.class_names = class_names or [
            name.strip() for name in env_class_names.split(",") if name.strip()
        ]
        self.model = None
        self._load_model()

    def _load_model(self):
        if self.model_path and os.path.exists(self.model_path):
            import tensorflow as tf  # Lazy import keeps startup fast when unused

            self.model = tf.keras.models.load_model(self.model_path)

    def predict(self, image_bytes: bytes) -> DiseaseResult:
        try:
            with Image.open(io.BytesIO(image_bytes)) as uploaded_image:
                if uploaded_image.format not in SUPPORTED_IMAGE_FORMATS:
                    raise InvalidImageError("Choose a JPG, PNG, or WebP image.")
                width, height = uploaded_image.size
                if width * height > MAX_IMAGE_PIXELS:
                    raise InvalidImageError(
                        "The uploaded image dimensions exceed the maximum supported size."
                    )
                uploaded_image.verify()
        except InvalidImageError:
            raise
        except Image.DecompressionBombError as exc:
            raise ValueError("The uploaded image dimensions exceed the maximum supported size.") from exc
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise ValueError("The uploaded file is not a valid image.") from exc

        try:
            with Image.open(io.BytesIO(image_bytes)) as uploaded_image:
                image = uploaded_image.convert("RGB").resize((224, 224))
        except Image.DecompressionBombError as exc:
            raise ValueError("The uploaded image dimensions exceed the maximum supported size.") from exc
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise ValueError("The uploaded file is not a valid image.") from exc

        if not self.model:
            return DiseaseResult(
                provenance=DataProvenance.UNAVAILABLE,
                model_available=False,
                note="No trained TensorFlow/Keras disease model is currently loaded.",
            )
        import numpy as np

        arr = np.expand_dims(np.asarray(image, dtype=np.float32) / 255.0, axis=0)
        preds = self.model.predict(arr, verbose=0)[0]
        idx = int(np.argmax(preds))
        label = self.class_names[idx] if idx < len(self.class_names) else f"class_{idx}"

        return DiseaseResult(
            provenance=DataProvenance.MODEL_PREDICTION,
            detected_label=label,
            confidence=float(preds[idx]),
            model_available=True,
        )