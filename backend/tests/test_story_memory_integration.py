import uuid

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.ai.schemas.story import StoryEvent
from app.models.base import Base
from app.models.comic import Comic
from app.models.story_memory import StoryMemory
from app.services.story_memory_integration import (
    integrate_story_memory,
    StoryMemoryIntegrationError,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")

    # Only create the two tables needed by these integration tests.
    Comic.__table__.create(engine)
    StoryMemory.__table__.create(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def comic_id(db_session):
    comic = Comic(
        title="Test Comic",
        original_filename="test.pdf",
        stored_filename="test-stored.pdf",
        storage_path="uploads/test-stored.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
    )

    db_session.add(comic)
    db_session.commit()

    return comic.id


def create_event(
    event_id,
    page_number,
    description,
    participants=None,
):
    return StoryEvent(
        event_id=event_id,
        page_number=page_number,
        event_type="story_event",
        description=description,
        participants=participants or [],
    )


def test_integration_creates_story_memory(
    db_session,
    comic_id,
):
    events = [
        create_event(
            "event-001",
            1,
            "The hero enters the village.",
        ),
        create_event(
            "event-002",
            2,
            "The hero meets a mysterious stranger.",
        ),
    ]

    result = integrate_story_memory(
        db_session,
        comic_id,
        events,
    )

    memory = result["memory"]

    assert memory.comic_id == comic_id
    assert len(memory.key_facts) == 2
    assert memory.last_analyzed_page == 2
    assert "enters the village" in memory.summary

    db_session.commit()

    saved_memory = db_session.scalar(
        select(StoryMemory).where(
            StoryMemory.comic_id == comic_id
        )
    )

    assert saved_memory is not None
    assert len(saved_memory.key_facts) == 2


def test_integration_builds_timeline(
    db_session,
    comic_id,
):
    events = [
        create_event("event-002", 3, "The hero finds a key."),
        create_event("event-001", 1, "The hero enters a room."),
    ]

    result = integrate_story_memory(
        db_session,
        comic_id,
        events,
    )

    timeline = result["timeline"]

    assert timeline.total_events == 2
    assert [
        entry.event.event_id
        for entry in timeline.entries
    ] == ["event-001", "event-002"]


def test_integration_runs_continuity_analysis(
    db_session,
    comic_id,
):
    events = [
        create_event(
            "event-001",
            1,
            "Aria is alive.",
        ),
        create_event(
            "event-002",
            2,
            "Aria is dead.",
        ),
    ]

    result = integrate_story_memory(
        db_session,
        comic_id,
        events,
    )

    issue_types = {
        issue.issue_type
        for issue in result["continuity_analysis"].issues
    }

    assert (
        "possible_character_status_contradiction"
        in issue_types
    )


def test_integration_stores_continuity_and_timeline(
    db_session,
    comic_id,
):
    events = [
        create_event(
            "event-001",
            1,
            "The mystery remains unresolved.",
        ),
    ]

    result = integrate_story_memory(
        db_session,
        comic_id,
        events,
    )

    state = result["memory"].current_story_state

    assert "timeline" in state
    assert "character_mappings" in state
    assert "continuity_analysis" in state
    assert len(result["memory"].unresolved_threads) == 1


def test_integration_updates_existing_memory(
    db_session,
    comic_id,
):
    first_events = [
        create_event(
            "event-001",
            1,
            "The hero enters the village.",
        ),
    ]

    first_result = integrate_story_memory(
        db_session,
        comic_id,
        first_events,
    )

    first_memory_id = first_result["memory"].id

    db_session.commit()

    updated_events = [
        create_event(
            "event-001",
            1,
            "The hero enters the village.",
        ),
        create_event(
            "event-002",
            4,
            "The hero discovers a hidden temple.",
        ),
    ]

    second_result = integrate_story_memory(
        db_session,
        comic_id,
        updated_events,
    )

    db_session.commit()

    saved_memories = db_session.scalars(
        select(StoryMemory).where(
            StoryMemory.comic_id == comic_id
        )
    ).all()

    assert len(saved_memories) == 1
    assert saved_memories[0].id == first_memory_id
    assert len(saved_memories[0].key_facts) == 2
    assert saved_memories[0].last_analyzed_page == 4
    assert second_result["memory"].id == first_memory_id


def test_empty_event_list_creates_empty_memory(
    db_session,
    comic_id,
):
    result = integrate_story_memory(
        db_session,
        comic_id,
        [],
    )

    memory = result["memory"]

    assert memory.summary == ""
    assert memory.key_facts == []
    assert memory.unresolved_threads == []
    assert memory.last_analyzed_page == 0
    assert result["timeline"].total_events == 0


def test_integration_does_not_commit_transaction(
    db_session,
    comic_id,
):
    events = [
        create_event(
            "event-001",
            1,
            "The hero enters the village.",
        ),
    ]

    integrate_story_memory(
        db_session,
        comic_id,
        events,
    )

    assert db_session.in_transaction()

    # The caller decides whether to commit or roll back.
    db_session.rollback()

    saved_memory = db_session.scalar(
        select(StoryMemory).where(
            StoryMemory.comic_id == comic_id
        )
    )

    assert saved_memory is None


def test_integration_rejects_non_uuid_comic_id(db_session):
    events = [
        create_event("event-001", 1, "A test event."),
    ]

    with pytest.raises(Exception):
        integrate_story_memory(
            db_session,
            "not-a-uuid",
            events,
        )


def test_integration_rejects_duplicate_event_ids(
    db_session,
    comic_id,
):
    events = [
        create_event("event-001", 1, "First event."),
        create_event("event-001", 2, "Duplicate event."),
    ]

    with pytest.raises(Exception):
        integrate_story_memory(
            db_session,
            comic_id,
            events,
        )


