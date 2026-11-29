import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterProfile,
)
from app.models import Base, Character, Comic
from app.services.character_persistence import (
    get_character_profiles,
    save_character_profiles,
)


@pytest.fixture
def db():
    """Create an isolated in-memory SQLite database."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    session = TestingSessionLocal()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def comic(db):
    """Create a comic for character persistence tests."""

    comic = Comic(
        title="Test Comic",
        original_filename="test-comic.pdf",
        stored_filename="test-comic-unique.pdf",
        storage_path="uploads/originals/test-comic-unique.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=1024,
        page_count=5,
        processing_status="completed",
    )

    db.add(comic)
    db.commit()
    db.refresh(comic)

    return comic


def create_profile(
    character_label="Character A",
    character_id=None,
    hair="Black",
    personality_indicators=None,
    personality_evidence=None,
):
    """Build a reusable character profile for testing."""

    return CharacterProfile(
        character_id=str(character_id or uuid.uuid4()),
        character_label=character_label,
        name="Alex",
        aliases=["Hero"],
        appearance=CharacterAppearance(
            apparent_age="Young adult",
            hair=hair,
            eyes="Brown",
            distinguishing_features=["Scar on cheek"],
        ),
        clothing=CharacterClothing(
            outfit_description="Dark jacket",
            accessories=["Necklace"],
        ),
        personality_indicators=(
            personality_indicators or []
        ),
        personality_evidence=(
            personality_evidence or []
        ),
        first_appearance_page=1,
        observed_pages=[1, 2],
        additional_notes=["Main character"],
    )


def test_save_and_retrieve_character(db, comic):
    profile = create_profile()

    saved_profiles = save_character_profiles(
        db=db,
        comic_id=comic.id,
        profiles=[profile],
    )

    assert len(saved_profiles) == 1
    assert saved_profiles[0].character_label == "Character A"
    assert saved_profiles[0].appearance.hair == "Black"

    stored_character = db.query(Character).one()

    assert stored_character.comic_id == comic.id
    assert stored_character.character_label == "Character A"


def test_update_existing_character_preserves_uuid(db, comic):
    original_profile = create_profile()

    save_character_profiles(
        db=db,
        comic_id=comic.id,
        profiles=[original_profile],
    )

    original_character = db.query(Character).one()
    original_database_id = original_character.id

    updated_profile = create_profile(
        character_id=uuid.uuid4(),
        hair="Silver",
    )

    saved_profiles = save_character_profiles(
        db=db,
        comic_id=comic.id,
        profiles=[updated_profile],
    )

    updated_character = db.query(Character).one()

    assert updated_character.id == original_database_id
    assert updated_character.appearance["hair"] == "Silver"
    assert len(saved_profiles) == 1


def test_same_character_label_can_exist_in_different_comics(
    db,
    comic,
):
    second_comic = Comic(
        title="Second Comic",
        original_filename="second.pdf",
        stored_filename="second-unique.pdf",
        storage_path="uploads/originals/second-unique.pdf",
        file_type="pdf",
        mime_type="application/pdf",
        file_size_bytes=2048,
        page_count=3,
        processing_status="completed",
    )

    db.add(second_comic)
    db.commit()
    db.refresh(second_comic)

    profile_one = create_profile(character_label="Hero")
    profile_two = create_profile(character_label="Hero")

    save_character_profiles(
        db=db,
        comic_id=comic.id,
        profiles=[profile_one],
    )

    save_character_profiles(
        db=db,
        comic_id=second_comic.id,
        profiles=[profile_two],
    )

    first_profiles = get_character_profiles(
        db=db,
        comic_id=comic.id,
    )

    second_profiles = get_character_profiles(
        db=db,
        comic_id=second_comic.id,
    )

    assert len(first_profiles) == 1
    assert len(second_profiles) == 1

    assert (
        first_profiles[0].character_id
        != second_profiles[0].character_id
    )


def test_personality_evidence_is_persisted(db, comic):
    evidence = [
        {
            "indicator": "brave",
            "evidence_type": "action",
            "evidence_text": "protecting",
            "page_number": 2,
        }
    ]

    profile = create_profile(
        personality_indicators=["brave"],
        personality_evidence=evidence,
    )

    saved_profiles = save_character_profiles(
        db=db,
        comic_id=comic.id,
        profiles=[profile],
    )

    assert saved_profiles[0].personality_indicators == ["brave"]
    assert saved_profiles[0].personality_evidence == evidence
