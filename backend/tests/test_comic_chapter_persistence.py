
import uuid

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models import Base
from app.models.generated_story import GeneratedStoryline

from app.services.comic_chapter_persistence import (
    save_generated_comic_chapter,
    ComicChapterPersistenceError,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite+pysqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def storyline(db_session):
    record = GeneratedStoryline(
        creation_mode="new",
        content_mode="standard",
        story_idea="A hero discovers a hidden world.",
        request_data={},
        storyline_data={},
        provider="mock",
        model="local-test",
    )

    db_session.add(record)
    db_session.flush()

    return record


@pytest.fixture
def rendered_files(tmp_path):
    page = tmp_path / "page_001.png"
    pdf = tmp_path / "chapter_01.pdf"

    page.write_bytes(b"fake-page-image")
    pdf.write_bytes(b"%PDF-fake-test")

    return page, pdf


def test_saves_generated_comic_chapter(
    db_session,
    storyline,
    rendered_files,
):
    page, pdf = rendered_files

    result = save_generated_comic_chapter(
        db_session,
        storyline_id=storyline.id,
        chapter_number=1,
        request={"visual_style": "Manga"},
        panels=[
            {"panel_number": 1},
            {"panel_number": 2},
        ],
        assembly_result={
            "total_panels": 2,
            "total_pages": 1,
            "pages": [
                {
                    "page_number": 1,
                    "image_path": str(page),
                    "panel_numbers": [1, 2],
                }
            ],
        },
        pdf_result={
            "pdf_path": str(pdf),
            "total_pages": 1,
            "dpi": 150,
        },
        provider="mock-image",
        model="local-placeholder",
    )

    assert result.storyline_id == storyline.id
    assert result.chapter_number == 1
    assert result.total_panels == 2
    assert result.total_pages == 1
    assert result.pdf_path == str(pdf.resolve())


def test_rerender_updates_existing_chapter(
    db_session,
    storyline,
    rendered_files,
):
    page, pdf = rendered_files

    arguments = {
        "storyline_id": storyline.id,
        "chapter_number": 1,
        "request": {"visual_style": "Manga"},
        "panels": [{"panel_number": 1}],
        "assembly_result": {
            "total_panels": 1,
            "total_pages": 1,
            "pages": [
                {
                    "page_number": 1,
                    "image_path": str(page),
                    "panel_numbers": [1],
                }
            ],
        },
        "pdf_result": {
            "pdf_path": str(pdf),
            "total_pages": 1,
            "dpi": 150,
        },
        "provider": "mock-image",
        "model": "local-placeholder",
    }

    first = save_generated_comic_chapter(
        db_session,
        **arguments,
    )

    first_id = first.id

    arguments["panels"] = [
        {"panel_number": 1},
        {"panel_number": 2},
    ]

    arguments["assembly_result"]["total_panels"] = 2
    arguments["assembly_result"]["pages"][0]["panel_numbers"] = [1, 2]

    second = save_generated_comic_chapter(
        db_session,
        **arguments,
    )

    assert second.id == first_id
    assert second.total_panels == 2


def test_rejects_missing_storyline(
    db_session,
    rendered_files,
):
    page, pdf = rendered_files

    with pytest.raises(
        ComicChapterPersistenceError,
        match="Storyline was not found",
    ):
        save_generated_comic_chapter(
            db_session,
            storyline_id=uuid.uuid4(),
            chapter_number=1,
            request={},
            panels=[{"panel_number": 1}],
            assembly_result={
                "total_panels": 1,
                "total_pages": 1,
                "pages": [
                    {
                        "page_number": 1,
                        "image_path": str(page),
                        "panel_numbers": [1],
                    }
                ],
            },
            pdf_result={"pdf_path": str(pdf)},
            provider="mock-image",
            model="local-placeholder",
        )


def test_rejects_missing_pdf(
    db_session,
    storyline,
    rendered_files,
):
    page, _ = rendered_files

    with pytest.raises(
        ComicChapterPersistenceError,
        match="PDF file does not exist",
    ):
        save_generated_comic_chapter(
            db_session,
            storyline_id=storyline.id,
            chapter_number=1,
            request={},
            panels=[{"panel_number": 1}],
            assembly_result={
                "total_panels": 1,
                "total_pages": 1,
                "pages": [
                    {
                        "page_number": 1,
                        "image_path": str(page),
                        "panel_numbers": [1],
                    }
                ],
            },
            pdf_result={
                "pdf_path": str(page.parent / "missing.pdf")
            },
            provider="mock-image",
            model="local-placeholder",
        )
