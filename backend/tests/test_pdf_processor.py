import json

import fitz
import pytest

from app.services.pdf_processor import (
    PDFProcessingError,
    process_pdf,
)


def create_sample_pdf(path, page_count=3):
    document = fitz.open()

    for page_number in range(1, page_count + 1):
        page = document.new_page()
        page.insert_text(
            (72, 72),
            f"HOSHIKAI test page {page_number}",
        )

    document.save(str(path))
    document.close()


def test_process_pdf_successfully(tmp_path):
    pdf_path = tmp_path / "sample_comic.pdf"
    output_dir = tmp_path / "processed"

    create_sample_pdf(pdf_path, page_count=3)

    result = process_pdf(
        pdf_path=pdf_path,
        output_dir=output_dir,
        batch_size=2,
    )

    assert result["page_count"] == 3
    assert result["rendered_pages"] == 3
    assert len(result["images"]) == 3

    for image_filename in result["images"]:
        assert (output_dir / image_filename).exists()

    text_file = output_dir / "extracted_text.json"
    assert text_file.exists()

    extracted_data = json.loads(
        text_file.read_text(encoding="utf-8")
    )

    assert len(extracted_data) == 3
    assert "HOSHIKAI test page 1" in extracted_data[0]["text"]


def test_reject_missing_pdf(tmp_path):
    with pytest.raises(PDFProcessingError):
        process_pdf(
            pdf_path=tmp_path / "missing.pdf",
            output_dir=tmp_path / "processed",
        )


def test_reject_non_pdf_file(tmp_path):
    text_file = tmp_path / "not_a_pdf.txt"
    text_file.write_text("This is not a PDF.")

    with pytest.raises(PDFProcessingError):
        process_pdf(
            pdf_path=text_file,
            output_dir=tmp_path / "processed",
        )


def test_reject_pdf_over_page_limit(tmp_path):
    pdf_path = tmp_path / "large_comic.pdf"

    create_sample_pdf(pdf_path, page_count=3)

    with pytest.raises(PDFProcessingError):
        process_pdf(
            pdf_path=pdf_path,
            output_dir=tmp_path / "processed",
            max_pages=2,
        )
