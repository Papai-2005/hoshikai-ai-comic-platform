
from pathlib import Path

import pytest
from PIL import Image

from app.services.comic_page_assembler import (
    ComicPageAssemblyError,
    assemble_comic_pages,
    export_comic_pdf,
)


@pytest.fixture
def panel_images(tmp_path):
    paths = []

    for index in range(5):
        path = tmp_path / f"panel_{index + 1}.png"

        Image.new(
            "RGB",
            (400, 600),
            (50 + index * 30, 100, 150),
        ).save(path)

        paths.append(path)

    return paths


def test_assemble_multiple_comic_pages(panel_images, tmp_path):
    result = assemble_comic_pages(
        panel_images=panel_images,
        output_dir=str(tmp_path / "pages"),
        chapter_number=1,
        page_width=800,
        page_height=1200,
        panels_per_page=4,
        columns=2,
        margin=30,
        gutter=20,
    )

    assert result["total_panels"] == 5
    assert result["total_pages"] == 2
    assert len(result["pages"]) == 2

    assert result["pages"][0]["panel_numbers"] == [1, 2, 3, 4]
    assert result["pages"][1]["panel_numbers"] == [5]

    for page in result["pages"]:
        assert Path(page["image_path"]).is_file()


def test_assembled_page_dimensions(panel_images, tmp_path):
    result = assemble_comic_pages(
        panel_images=panel_images[:2],
        output_dir=str(tmp_path / "pages"),
        chapter_number=1,
        page_width=800,
        page_height=1200,
    )

    with Image.open(result["pages"][0]["image_path"]) as image:
        assert image.size == (800, 1200)


def test_panel_dictionary_inputs_are_sorted(panel_images, tmp_path):
    inputs = [
        {"panel_number": 2, "image_path": str(panel_images[1])},
        {"panel_number": 1, "image_path": str(panel_images[0])},
    ]

    result = assemble_comic_pages(
        inputs,
        str(tmp_path / "pages"),
        chapter_number=2,
    )

    assert result["pages"][0]["panel_numbers"] == [1, 2]


def test_original_panels_are_not_modified(panel_images, tmp_path):
    original_bytes = [
        path.read_bytes() for path in panel_images
    ]

    assemble_comic_pages(
        panel_images,
        str(tmp_path / "pages"),
        chapter_number=1,
    )

    for index, path in enumerate(panel_images):
        assert path.read_bytes() == original_bytes[index]


def test_empty_panel_list_raises_error(tmp_path):
    with pytest.raises(ComicPageAssemblyError):
        assemble_comic_pages(
            [],
            str(tmp_path / "pages"),
            chapter_number=1,
        )


def test_missing_panel_image_raises_error(tmp_path):
    with pytest.raises(ComicPageAssemblyError):
        assemble_comic_pages(
            [tmp_path / "missing.png"],
            str(tmp_path / "pages"),
            chapter_number=1,
        )


def test_invalid_page_layout_raises_error(panel_images, tmp_path):
    with pytest.raises(ComicPageAssemblyError):
        assemble_comic_pages(
            panel_images,
            str(tmp_path / "pages"),
            chapter_number=1,
            page_width=100,
            page_height=100,
            margin=80,
        )


def test_export_multi_page_pdf(panel_images, tmp_path):
    assembled = assemble_comic_pages(
        panel_images,
        str(tmp_path / "pages"),
        chapter_number=1,
        page_width=800,
        page_height=1200,
    )

    pdf_path = tmp_path / "exports" / "chapter_01.pdf"

    result = export_comic_pdf(
        assembled["pages"],
        str(pdf_path),
    )

    assert Path(result["pdf_path"]).is_file()
    assert result["total_pages"] == 2
    assert pdf_path.read_bytes().startswith(b"%PDF")


def test_pdf_export_rejects_invalid_dpi(panel_images, tmp_path):
    with pytest.raises(ComicPageAssemblyError):
        export_comic_pdf(
            panel_images[:1],
            str(tmp_path / "chapter.pdf"),
            dpi=20,
        )
