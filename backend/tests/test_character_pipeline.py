import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterObservation,
)
from app.models import Base, Comic
from app.services.character_pipeline import (
    process_character_observations,
)


def test_complete_character_pipeline():
    """Test profile building, personality analysis and persistence."""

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

    db = TestingSessionLocal()

    try:
        comic = Comic(
            title="Pipeline Test Comic",
            original_filename="pipeline-test.pdf",
            stored_filename="pipeline-test-unique.pdf",
            storage_path="uploads/originals/pipeline-test-unique.pdf",
            file_type="pdf",
            mime_type="application/pdf",
            file_size_bytes=1024,
            page_count=3,
            processing_status="completed",
        )

        db.add(comic)
        db.commit()
        db.refresh(comic)

        observations = [
            CharacterObservation(
                character_label="Hero",
                page_number=1,
                visual_description="A young hero wearing a dark jacket.",
                appearance=CharacterAppearance(
                    apparent_age="Young adult",
                    hair="Black",
                    distinguishing_features=["Scar on cheek"],
                ),
                clothing=CharacterClothing(
                    outfit_description="Dark jacket",
                ),
                expressions=["Determined"],
                actions=["protecting"],
                dialogue=["I will protect everyone."],
            ),
            CharacterObservation(
                character_label="Hero",
                page_number=2,
                visual_description="The hero protects another character.",
                appearance=CharacterAppearance(
                    hair="Black",
                    eyes="Brown",
                ),
                clothing=CharacterClothing(
                    outfit_description="Dark jacket",
                ),
                expressions=["Brave"],
                actions=["fighting"],
                dialogue=[],
            ),
        ]

        profiles = process_character_observations(
            db=db,
            comic_id=comic.id,
            observations=observations,
        )

        assert len(profiles) == 1

        hero = profiles[0]

        assert hero.character_label == "Hero"
        assert hero.appearance.hair == "Black"
        assert hero.observed_pages == [1, 2]

        assert "brave" in hero.personality_indicators
        assert len(hero.personality_evidence) >= 1

        assert uuid.UUID(hero.character_id)

    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()