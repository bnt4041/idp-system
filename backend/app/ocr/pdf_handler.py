import logging
import subprocess
import tempfile
from pathlib import Path

import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


def is_pdf(file_path: str) -> bool:
    return Path(file_path).suffix.lower() == ".pdf"


def get_pdf_page_count(file_path: str) -> int:
    doc = fitz.open(file_path)
    count = len(doc)
    doc.close()
    return count


def is_scanned_pdf(file_path: str) -> bool:
    """Determina si un PDF es escaneado (sin texto extraíble)."""
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    # Si tiene muy poco texto, probablemente es escaneado
    return len(text.strip()) < 50


def extract_text_from_pdf(file_path: str) -> str | None:
    """Extrae texto directo de un PDF (no escaneado)."""
    doc = fitz.open(file_path)
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    text = "\n".join(text_parts).strip()
    return text if text else None


def pdf_to_images(file_path: str, output_dir: str) -> list[str]:
    """Convierte cada página del PDF a imagen PNG."""
    doc = fitz.open(file_path)
    image_paths = []

    for i, page in enumerate(doc):
        # Renderizar a resolución alta para OCR
        pix = page.get_pixmap(dpi=300)
        image_path = str(Path(output_dir) / f"page_{i:04d}.png")
        pix.save(image_path)
        image_paths.append(image_path)

    doc.close()
    return image_paths


def run_ocrmypdf(input_path: str, output_path: str) -> bool:
    """Aplica OCRmyPDF para generar un PDF con capa de texto."""
    try:
        subprocess.run(
            [
                "ocrmypdf",
                "--skip-text",
                "--language", "spa+eng",
                "--deskew",
                "--clean",
                "--force-ocr",
                input_path,
                output_path,
            ],
            check=True,
            capture_output=True,
            timeout=300,
        )
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        logger.warning(f"OCRmyPDF falló: {e}")
        return False
