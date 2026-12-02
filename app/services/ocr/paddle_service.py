import logging
import os
import threading
from typing import Tuple

os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
os.environ.setdefault("FLAGS_use_mkldnn", "0")
os.environ.setdefault("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK", "True")

import numpy as np
# pyrefly: ignore [missing-import]
import cv2
from app.core.config import settings
from app.services.ocr.parser import OCRParser

logger = logging.getLogger("PaddleOCRService")


def _extract_avg_confidence(ocr_result) -> float:
    scores = []
    if not ocr_result:
        return 0.0
    for page in ocr_result:
        if page is None:
            continue
        if hasattr(page, "get") or isinstance(page, dict):
            rec_scores = page.get("rec_scores") or []
            for s in rec_scores:
                try:
                    scores.append(float(s))
                except Exception:
                    continue
            continue
        for line in page:
            try:
                _box, (_text, score) = line
                scores.append(float(score))
            except Exception:
                continue
    if not scores:
        return 0.90
    avg = sum(scores) / len(scores)
    return round(max(0.0, min(1.0, avg)), 4)


class PaddleOCRService:
    _instance = None

    def __init__(self):
        self._ocr = None
        self._available = None
        self._init_lock = threading.Lock()
        self._infer_lock = threading.Lock()

    @property
    def is_available(self) -> bool:
        if self._available is None:
            try:
                import paddleocr  # noqa: F401
                self._available = True
            except ImportError:
                self._available = False
        return self._available

    @property
    def is_loaded(self) -> bool:
        return self._ocr is not None

    @property
    def ocr(self):
        if self._ocr is None:
            with self._init_lock:
                if self._ocr is None:
                    import paddleocr
                    from paddleocr import PaddleOCR

                    try:
                        import torch
                        use_gpu = torch.cuda.is_available()
                    except Exception:
                        use_gpu = False

                    version_str = getattr(paddleocr, "__version__", "2.0.0")
                    try:
                        major_ver = int(str(version_str).split(".")[0])
                    except Exception:
                        major_ver = 2

                    logger.info(
                        "Initializing PaddleOCR v%s (lang=vi, use_gpu=%s)...",
                        version_str,
                        use_gpu,
                    )
                    if major_ver >= 3:
                        self._ocr = PaddleOCR(
                            lang="vi",
                            text_detection_model_name="PP-OCRv5_mobile_det",
                            text_recognition_model_name="latin_PP-OCRv5_mobile_rec",
                            use_doc_orientation_classify=False,
                            use_doc_unwarping=False,
                            use_textline_orientation=False,
                            enable_mkldnn=False,
                            cpu_threads=max(1, settings.local_stt_cpu_threads),
                            device="gpu:0" if use_gpu else "cpu",
                        )
                    else:
                        self._ocr = PaddleOCR(
                            lang="vi",
                            use_angle_cls=False,
                            use_gpu=use_gpu,
                            enable_mkldnn=False,
                            show_log=False,
                        )
                    self._major_ver = major_ver
                    logger.info("PaddleOCR v%s initialized and ready.", version_str)
        return self._ocr

    def warmup(self) -> bool:
        """Preloads PaddleOCR weights into memory during server startup."""
        if not self.is_available:
            return False
        try:
            _ = self.ocr
            return True
        except Exception as e:
            logger.warning("PaddleOCR warmup failed: %s", e)
            return False

    def process_image_with_confidence(self, image_bytes: bytes) -> Tuple[str, float]:
        """
        Thread-safe OCR on image bytes returning (extracted_text, avg_confidence).
        """
        if not self.is_available:
            raise RuntimeError("PaddleOCR is not installed or available.")

        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise ValueError("Could not decode image from bytes")

        max_dim = settings.ocr_max_image_dim
        h, w = img.shape[:2]
        if max_dim > 0 and max(h, w) > max_dim:
            scale = max_dim / float(max(h, w))
            img = cv2.resize(
                img,
                (int(w * scale), int(h * scale)),
                interpolation=cv2.INTER_AREA,
            )

        # PaddleOCR is not thread-safe on CPU; serialize inference with a lock
        engine = self.ocr
        major_ver = getattr(self, "_major_ver", 2)
        with self._infer_lock:
            if major_ver >= 3:
                result = engine.ocr(img)
            else:
                result = engine.ocr(img, cls=False)

        text = OCRParser.parse(result)
        confidence = _extract_avg_confidence(result) if text else 0.0
        return text, confidence

    def process_image(self, image_bytes: bytes) -> str:
        """
        Processes an image from bytes, runs OCR, and returns the extracted text.
        """
        text, _ = self.process_image_with_confidence(image_bytes)
        return text


# Create a default instance to be imported and used across the app
ocr_service = PaddleOCRService()
