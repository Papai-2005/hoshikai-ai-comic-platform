
import asyncio
from pathlib import Path

from httpcore2 import request
import pytest

from app.ai.providers.mock_image import MockImageGenerationProvider
from app.ai.schemas.panel import (
    ComicPanel,
    PanelCharacter,
    PanelDialogue,
    PanelLayout,
    PanelShotType,
)
from app.ai.schemas.visual_reference import (
    CharacterVisualReference,
    VisualConsistencyContext,
)
from app.services.panel_prompt import build_panel_prompt
from app.services.panel_generation import (
    generate_chapter_panel_images,
    generate_panel_image,
)


def make_panel(number=1):
    return ComicPanel(
        panel_number=number,
        scene_description="A warrior stands in a dark forest.",
        background="Dense forest at night",
        shot_type=PanelShotType.WIDE_SHOT,
        layout=PanelLayout.LANDSCAPE,
        characters=[
            PanelCharacter(
                character_id="character-001",
                character_name="Arin",
                action="Holding a sword",
                emotion="Determined",
            )
        ],
        dialogue=[
            PanelDialogue(
                character_id="character-001",
                character_name="Arin",
                text="I will protect everyone.",
            )
        ],
    )


def make_context():
    return VisualConsistencyContext(
        visual_style="Japanese manga",
        references=[
            CharacterVisualReference(
                character_id="character-001",
                character_name="Arin",
                appearance_description="Young warrior with a slim build.",
                hair_description="Short black hair",
                eye_description="Blue eyes",
                clothing_description="Dark blue jacket",
                distinguishing_features=["Scar over left eyebrow"],
            )
        ],
        consistency_instructions="Maintain consistent character identity.",
    )


def test_build_panel_prompt():
    prompt = build_panel_prompt(make_panel(), make_context())

    assert "Japanese manga" in prompt
    assert "dark forest" in prompt
    assert "Arin" in prompt
    assert "Short black hair" in prompt
    assert "speech bubbles" in prompt


def test_build_panel_prompt_includes_dialogue_separation():
    prompt = build_panel_prompt(make_panel(), make_context())

    assert "Do not generate text" in prompt
    assert "speech bubbles" in prompt


def test_build_panel_prompt_without_characters():
    panel = make_panel().model_copy(
        update={"characters": []}
    )

    prompt = build_panel_prompt(panel, make_context())

    assert "dark forest" in prompt


def test_build_panel_prompt_with_optional_camera_details():
    panel = make_panel().model_copy(
        update={
            "camera_angle": "Low angle",
            "lighting": "Moonlight",
            "visual_style": "High contrast ink",
        }
    )

    prompt = build_panel_prompt(panel, make_context())

    assert "Low angle" in prompt
    assert "Moonlight" in prompt
    assert "High contrast ink" in prompt


def test_generate_single_panel_image(tmp_path):
    provider = MockImageGenerationProvider(output_dir=tmp_path)

    result = asyncio.run(
        generate_panel_image(
            panel=make_panel(),
            visual_context=make_context(),
            provider=provider,
            output_dir=tmp_path,
        )
    )

    assert result["panel_number"] == 1
    assert Path(result["image_path"]).is_file()
    assert result["provider"] == "mock-image"


def test_generate_chapter_panel_images(tmp_path):
    provider = MockImageGenerationProvider(output_dir=tmp_path)

    panels = [make_panel(1), make_panel(2)]

    result = asyncio.run(
        generate_chapter_panel_images(
            panels=panels,
            visual_context=make_context(),
            provider=provider,
            output_dir=tmp_path,
        )
    )

    assert result["total_panels"] == 2
    assert result["successful_panels"] == 2
    assert result["failed_panels"] == 0
    assert len(result["results"]) == 2


def test_generate_chapter_preserves_successful_panels(tmp_path):
    class FailingProvider(MockImageGenerationProvider):
        async def generate_image(self, request):
            if "Scene: A warrior stands in a dark forest." in request.prompt:
                raise RuntimeError("Simulated image generation failure")

            return await super().generate_image(request)

    provider = FailingProvider(output_dir=tmp_path)

    panels = [
        make_panel(1),
        make_panel(2).model_copy(
            update={
                "scene_description": "A warrior enters a bright castle."
            }
        ),
    ]

    result = asyncio.run(
        generate_chapter_panel_images(
            panels=panels,
            visual_context=make_context(),
            provider=provider,
            output_dir=tmp_path,
        )
    )

    assert result["total_panels"] == 2
    assert result["successful_panels"] == 1
    assert result["failed_panels"] == 1
    assert result["failures"][0]["panel_number"] == 1


def test_generate_empty_chapter(tmp_path):
    provider = MockImageGenerationProvider(output_dir=tmp_path)

    result = asyncio.run(
        generate_chapter_panel_images(
            panels=[],
            visual_context=make_context(),
            provider=provider,
            output_dir=tmp_path,
        )
    )

    assert result["total_panels"] == 0
    assert result["successful_panels"] == 0
    assert result["failed_panels"] == 0
