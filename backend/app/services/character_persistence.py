import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.schemas.character import (
    CharacterAppearance,
    CharacterClothing,
    CharacterProfile,
)
from app.models.character import Character


class CharacterPersistenceError(Exception):
    """Raised when character profile persistence fails."""


def save_character_profiles(
    db: Session,
    comic_id: uuid.UUID | str,
    profiles: list[CharacterProfile],
) -> list[CharacterProfile]:
    """Save or update character profiles for a comic."""

    try:
        comic_uuid = uuid.UUID(str(comic_id))

        for profile in profiles:
            character_uuid = uuid.UUID(profile.character_id)

            existing_character = db.scalar(
                select(Character).where(
                    Character.comic_id == comic_uuid,
                    Character.character_label == profile.character_label,
                )
            )

            if existing_character is None:
                character = Character(
                    id=character_uuid,
                    comic_id=comic_uuid,
                    character_label=profile.character_label,
                )
                db.add(character)
            else:
                # Preserve the existing database UUID.
                character = existing_character

            character.name = profile.name
            character.aliases = profile.aliases
            character.appearance = profile.appearance.model_dump(
                mode="json"
            )
            character.clothing = profile.clothing.model_dump(
                mode="json"
            )
            character.personality_indicators = (
                profile.personality_indicators
            )
            character.personality_evidence = (
                profile.personality_evidence
            )
            character.first_appearance_page = (
                profile.first_appearance_page
            )
            character.observed_pages = profile.observed_pages
            character.additional_notes = profile.additional_notes

        db.commit()

        return get_character_profiles(
            db=db,
            comic_id=comic_uuid,
        )

    except Exception as error:
        db.rollback()

        if isinstance(error, CharacterPersistenceError):
            raise

        raise CharacterPersistenceError(
            "Unable to save character profiles."
        ) from error


def get_character_profiles(
    db: Session,
    comic_id: uuid.UUID | str,
) -> list[CharacterProfile]:
    """Retrieve all character profiles belonging to a comic."""

    try:
        comic_uuid = uuid.UUID(str(comic_id))

        characters = db.scalars(
            select(Character)
            .where(Character.comic_id == comic_uuid)
            .order_by(
                Character.first_appearance_page.asc()
            )
        ).all()

        profiles = []

        for character in characters:
            profile = CharacterProfile(
                character_id=str(character.id),
                character_label=character.character_label,
                name=character.name,
                aliases=character.aliases or [],
                appearance=CharacterAppearance.model_validate(
                    character.appearance
                ),
                clothing=CharacterClothing.model_validate(
                    character.clothing
                ),
                personality_indicators=(
                    character.personality_indicators or []
                ),
                personality_evidence=(
                    character.personality_evidence or []
                ),
                first_appearance_page=(
                    character.first_appearance_page
                ),
                observed_pages=character.observed_pages or [],
                additional_notes=character.additional_notes or [],
            )

            profiles.append(profile)

        return profiles

    except Exception as error:
        raise CharacterPersistenceError(
            "Unable to retrieve character profiles."
        ) from error
