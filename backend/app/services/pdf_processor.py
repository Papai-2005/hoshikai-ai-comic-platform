import json
from pathlib import Path

import pymupdf
from pypdf import PdfReader


class PDFProcessingError(Exception):
    """Raised when a comic PDF cannot be processed."""


def process_pdf(
    pdf_path: Path,
    output_dir: Path,
    dpi: int = 150,
    batch_size: int = 10,
    max_pages: int = 500,
) -> dict:
    """Extract text and render pages from a comic PDF."""

    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    if not pdf_path.exists() or not pdf_path.is_file():
        raise PDFProcessingError("The PDF file does not exist.")

    if pdf_path.suffix.lower() != ".pdf":
        raise PDFProcessingError("The uploaded file must have a .pdf extension.")

    if dpi < 72 or dpi > 300:
        raise PDFProcessingError("DPI must be between 72 and 300.")

    if batch_size < 1:
        raise PDFProcessingError("Batch size must be at least 1.")

    try:
        reader = PdfReader(str(pdf_path), strict=True)

        if reader.is_encrypted:
            raise PDFProcessingError(
                "Password-protected PDFs are not supported."
            )

        page_count = len(reader.pages)

        if page_count == 0:
            raise PDFProcessingError("The PDF contains no pages.")

        if page_count > max_pages:
            raise PDFProcessingError(
                f"The PDF has {page_count} pages. "
                f"The current limit is {max_pages}."
            )

        metadata = reader.metadata
        document_title = (
            metadata.title
            if metadata and metadata.title
            else pdf_path.stem
        )

        output_dir.mkdir(parents=True, exist_ok=True)

        extracted_pages = []
        rendered_images = []

        scale = dpi / 72
        matrix = pymupdf.Matrix(scale, scale)

        with pymupdf.open(str(pdf_path)) as document:

            if document.page_count != page_count:
                raise PDFProcessingError(
                    "PDF page count differs between the PDF readers."
                )

            for batch_start in range(0, page_count, batch_size):
                batch_end = min(batch_start + batch_size, page_count)

                for page_index in range(batch_start, batch_end):
                    page = document.load_page(page_index)
                    page_number = page_index + 1

                    text = page.get_text("text").strip()

                    image_filename = f"page_{page_number:04d}.png"
                    image_path = output_dir / image_filename

                    pixmap = page.get_pixmap(
                        matrix=matrix,
                        colorspace=pymupdf.csRGB,
                        alpha=False,
                    )

                    pixmap.save(str(image_path))

                    extracted_pages.append(
                        {
                            "page_number": page_number,
                            "text": text,
                            "image_filename": image_filename,
                        }
                    )

                    rendered_images.append(image_filename)

        text_output_path = output_dir / "extracted_text.json"

        with text_output_path.open("w", encoding="utf-8") as file:
            json.dump(
                extracted_pages,
                file,
                ensure_ascii=False,
                indent=2,
            )

        return {
            "title": document_title,
            "page_count": page_count,
            "rendered_pages": len(rendered_images),
            "output_directory": str(output_dir),
            "text_file": str(text_output_path),
            "images": rendered_images,
        }

    except PDFProcessingError:
        raise

    except Exception as error:
        raise PDFProcessingError(
            f"Unable to process the PDF: {error}"
        ) from error

