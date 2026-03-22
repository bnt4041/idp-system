import logging
from pathlib import Path

from paddleocr import PaddleOCR

logger = logging.getLogger(__name__)

# Instancia global para reutilización (PaddleOCR carga modelo una vez)
_ocr_instance: PaddleOCR | None = None


def get_paddle_ocr() -> PaddleOCR:
    global _ocr_instance
    if _ocr_instance is None:
        logger.info("Inicializando PaddleOCR...")
        _ocr_instance = PaddleOCR(
            use_angle_cls=True,
            lang="es",
            use_gpu=False,
            show_log=False,
        )
        logger.info("PaddleOCR inicializado correctamente")
    return _ocr_instance


def run_paddle_ocr(image_path: str) -> dict:
    """
    Ejecuta PaddleOCR sobre una imagen.
    Retorna: {text, confidence, blocks}
    """
    ocr = get_paddle_ocr()
    result = ocr.ocr(image_path, cls=True)

    if not result or not result[0]:
        return {"text": "", "confidence": 0.0, "blocks": []}

    blocks = []
    all_text = []
    total_conf = 0.0
    count = 0

    for page_result in result:
        if not page_result:
            continue
        for line in page_result:
            bbox = line[0]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            text_info = line[1]  # (text, confidence)
            text = text_info[0]
            conf = text_info[1]

            blocks.append({
                "text": text,
                "confidence": round(conf, 4),
                "bbox": bbox,
            })
            all_text.append(text)
            total_conf += conf
            count += 1

    avg_confidence = round(total_conf / count, 4) if count > 0 else 0.0
    full_text = "\n".join(all_text)

    return {
        "text": full_text,
        "confidence": avg_confidence,
        "blocks": blocks,
    }
