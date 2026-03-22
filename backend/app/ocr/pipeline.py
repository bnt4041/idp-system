"""
Pipeline principal de OCR.
Orquesta la detección de tipo de archivo, preprocesamiento, y ejecución de OCR.
"""

import logging
import tempfile
from pathlib import Path

from app.ocr.paddle_engine import run_paddle_ocr
from app.ocr.pdf_handler import (
    is_pdf,
    is_scanned_pdf,
    extract_text_from_pdf,
    pdf_to_images,
    get_pdf_page_count,
)

logger = logging.getLogger(__name__)


class OCRResult:
    def __init__(self, text: str, confidence: float, blocks: list, page_count: int = 1):
        self.text = text
        self.confidence = confidence
        self.blocks = blocks
        self.page_count = page_count

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "confidence": self.confidence,
            "blocks": self.blocks,
            "page_count": self.page_count,
        }


def process_ocr(file_path: str) -> OCRResult:
    """
    Pipeline OCR principal.
    1. Detectar tipo de archivo
    2. Si es PDF: extraer texto directo o convertir a imágenes
    3. Aplicar PaddleOCR
    4. Consolidar resultados
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {file_path}")

    logger.info(f"Iniciando OCR para: {file_path}")

    if is_pdf(file_path):
        return _process_pdf(file_path)
    else:
        return _process_image(file_path)


def _process_image(file_path: str) -> OCRResult:
    """Procesa una imagen directamente con PaddleOCR."""
    result = run_paddle_ocr(file_path)
    return OCRResult(
        text=result["text"],
        confidence=result["confidence"],
        blocks=result["blocks"],
        page_count=1,
    )


def _process_pdf(file_path: str) -> OCRResult:
    """Procesa un PDF: intenta texto directo, si no, OCR por páginas."""
    page_count = get_pdf_page_count(file_path)

    # Intentar extraer texto directo primero
    if not is_scanned_pdf(file_path):
        direct_text = extract_text_from_pdf(file_path)
        if direct_text and len(direct_text.strip()) > 50:
            logger.info("PDF con texto directo extraído")
            return OCRResult(
                text=direct_text,
                confidence=0.99,  # Texto nativo = alta confianza
                blocks=[],
                page_count=page_count,
            )

    # PDF escaneado: convertir a imágenes y aplicar OCR
    logger.info("PDF escaneado detectado, convirtiendo a imágenes...")
    with tempfile.TemporaryDirectory() as tmp_dir:
        image_paths = pdf_to_images(file_path, tmp_dir)

        all_text = []
        all_blocks = []
        total_conf = 0.0
        page_with_text = 0

        for i, img_path in enumerate(image_paths):
            logger.info(f"Procesando página {i + 1}/{len(image_paths)}")
            result = run_paddle_ocr(img_path)

            if result["text"]:
                all_text.append(result["text"])
                # Añadir número de página a cada bloque
                for block in result["blocks"]:
                    block["page"] = i
                    all_blocks.append(block)
                total_conf += result["confidence"]
                page_with_text += 1

        avg_confidence = round(total_conf / page_with_text, 4) if page_with_text > 0 else 0.0

        return OCRResult(
            text="\n\n".join(all_text),
            confidence=avg_confidence,
            blocks=all_blocks,
            page_count=page_count,
        )
