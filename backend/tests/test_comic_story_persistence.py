
import asyncio

import pytest
from sqlalchemy import select

import uuid

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

@pytest.fixture
def db_session():
    """Create an isolated in-memory SQLite database."""

    engine = create_engine("sqlite:///:memory:")

    # Create only the tables required by these tests.
    Comic.__table__.create(engine)
    ComicPage.__table__.create(engine)
    StoryMemory.__table__.create(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def comic_id():
    """Provide a unique UUID for each test comic."""

    return uuid.uuid4()

from app.ai.schemas.story import (
    DialogueLine,
    PlotDevelopment,
    StoryEvent,
    StoryEventExtractionResponse,
    StoryLocation,
)
from app.models.comic import Comic
from app.models.comic_page import ComicPage
from app.models.story_memory import StoryMemory
from app.services.comic_story_persistence import (
    ComicStoryPersistenceError,
    extract_and_persist_comic_story,
)


class FakeStoryProvider:
    """Fake story extraction provider for database tests."""

    provider_name = "fake"

    def __init__(self):
        self.calls = []

    async def extract_events(self, request):
        self.calls.append(request.page_number)

        event = StoryEvent(
            event_id=f"event-{request.page_number:03}",
            page_number=request.page_number,
            event_type="story_event",
            description=(
                f"Story event extracted from page "
                f"{request.page_number}."
            ),
            participants=[],
            evidence=[f"Page {request.page_number}"],
        )

        dialogue = DialogueLine(
            dialogue_id=f"dialogue-{request.page_number:03}",
            page_number=request.page_number,
            panel_order=1,
            speaker="Hero",
            text=f"Dialogue from page {request.page_number}.",
            dialogue_type="spoken",
            evidence=[f"Page {request.page_number}"],
        )

        location = StoryLocation(
            location_id="location-village",
            name="Village",
            description="A small village.",
            first_appearance_page=1,
            evidence=[f"Page {request.page_number}"],
        )

        development = PlotDevelopment(
            plot_development_id=f"plot-{request.page_number:03}",
            page_number=request.page_number,
            development_type="other",
            description=(
                f"Plot development on page {request.page_number}."
            ),
            involved_characters=["Hero"],
            related_event_ids=[event.event_id],
            status="ongoing",
            evidence=[f"Page {request.page_number}"],
        )

        return StoryEventExtractionResponse(
            page_number=request.page_number,
            events=[event],
            dialogues=[dialogue],
            locations=[location],
            plot_developments=[development],
        )


def create_processed_comic(
    db_session,
    comic_id,
    page_count=2,
):
    """Create a processed comic and its page records."""

    comic = Comic(
        id=comic_id,
        title="Test Comic",
        original_filename="test-comic.pdf",
        stored_filename="test-comic-stored.pdf",
        storage_path="uploads/test-comic.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        page_count=page_count,
        processing_status="completed",
    )

    db_session.add(comic)

    for page_number in range(1, page_count + 1):
        page = ComicPage(
            comic_id=comic_id,
            page_number=page_number,
            extracted_text=(
                f"Extracted text for page {page_number}."
            ),
            image_path=(
                f"uploads/pages/page-{page_number}.png"
            ),
        )
        db_session.add(page)

    db_session.flush()

    return comic


def test_extracts_and_persists_complete_comic(
    db_session,
    comic_id,
):
    create_processed_comic(db_session, comic_id)
    provider = FakeStoryProvider()

    result = asyncio.run(
        extract_and_persist_comic_story(
            db_session,
            comic_id,
            provider,
        )
    )

    assert result["comic_id"] == comic_id
    assert provider.calls == [1, 2]
    assert len(result["extraction"].events) == 2

    memory = db_session.scalar(
        select(StoryMemory).where(
            StoryMemory.comic_id == comic_id
        )
    )

    assert memory is not None
    assert memory.last_analyzed_page == 2
    assert len(memory.key_facts) == 2


def test_persists_dialogues_locations_and_plot_developments(
    db_session,
    comic_id,
):
    create_processed_comic(db_session, comic_id)
    provider = FakeStoryProvider()

    result = asyncio.run(
        extract_and_persist_comic_story(
            db_session,
            comic_id,
            provider,
        )
    )

    state = result["memory"].current_story_state

    assert len(state["dialogues"]) == 2
    assert len(state["locations"]) == 1
    assert len(state["plot_developments"]) == 2

    assert state["extraction_summary"] == {
        "total_events": 2,
        "total_dialogues": 2,
        "total_locations": 1,
        "total_plot_developments": 2,
    }


def test_reprocessing_updates_existing_story_memory(
    db_session,
    comic_id,
):
    create_processed_comic(db_session, comic_id)
    provider = FakeStoryProvider()

    first_result = asyncio.run(
        extract_and_persist_comic_story(
            db_session,
            comic_id,
            provider,
        )
    )

    first_memory_id = first_result["memory"].id

    second_result = asyncio.run(
        extract_and_persist_comic_story(
            db_session,
            comic_id,
            provider,
        )
    )

    memories = list(
        db_session.scalars(
            select(StoryMemory).where(
                StoryMemory.comic_id == comic_id
            )
        ).all()
    )

    assert len(memories) == 1
    assert second_result["memory"].id == first_memory_id
    assert len(second_result["memory"].key_facts) == 2


def test_rejects_comic_that_is_not_processed(
    db_session,
    comic_id,
):
    comic = Comic(
        id=comic_id,
        title="Unprocessed Comic",
        original_filename="unprocessed.pdf",
        stored_filename="unprocessed-stored.pdf",
        storage_path="uploads/unprocessed.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        page_count=0,
        processing_status="uploaded",
    )

    db_session.add(comic)
    db_session.flush()

    provider = FakeStoryProvider()

    with pytest.raises(
        ComicStoryPersistenceError,
        match="finish file processing",
    ):
        asyncio.run(
            extract_and_persist_comic_story(
                db_session,
                comic_id,
                provider,
            )
        )

    assert provider.calls == []


def test_rejects_missing_comic(
    db_session,
    comic_id,
):
    provider = FakeStoryProvider()

    with pytest.raises(
        ComicStoryPersistenceError,
        match="Comic was not found",
    ):
        asyncio.run(
            extract_and_persist_comic_story(
                db_session,
                comic_id,
                provider,
            )
        )


def test_rejects_missing_processed_pages(
    db_session,
    comic_id,
):
    comic = Comic(
        id=comic_id,
        title="Empty Comic",
        original_filename="empty.pdf",
        stored_filename="empty-stored.pdf",
        storage_path="uploads/empty.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        page_count=0,
        processing_status="completed",
    )

    db_session.add(comic)
    db_session.flush()

    provider = FakeStoryProvider()

    with pytest.raises(
        ComicStoryPersistenceError,
        match="No processed pages",
    ):
        asyncio.run(
            extract_and_persist_comic_story(
                db_session,
                comic_id,
                provider,
            )
        )

    assert provider.calls == []


def test_does_not_commit_callers_transaction(
    db_session,
    comic_id,
):
    create_processed_comic(db_session, comic_id)
    provider = FakeStoryProvider()

    asyncio.run(
        extract_and_persist_comic_story(
            db_session,
            comic_id,
            provider,
        )
    )

    assert db_session.in_transaction()
