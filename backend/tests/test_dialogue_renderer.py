
from pathlib import Path

import pytest
from PIL import Image

from app.ai.schemas.panel import PanelDialogue, DialogueType
from app.services.dialogue_renderer import (
    DialogueRenderingError,
    render_dialogue_on_panel,
)


@pytest.fixture
def panel_image(tmp_path):
    path = tmp_path / "panel.png"
    Image.new("RGB", (1024, 1024), (120, 150, 180)).save(path)
    return path


def test_render_speech_dialogue(panel_image, tmp_path):
    output = tmp_path / "speech.png"

    dialogue = [
        PanelDialogue(
            character_id="char-1",
            character_name="Arin",
            text="I will protect everyone!",
            dialogue_type=DialogueType.SPEECH,
        )
    ]

    result = render_dialogue_on_panel(
        str(panel_image), dialogue, str(output)
    )

    assert Path(result).is_file()
    assert Image.open(result).size == (1024, 1024)


def test_render_all_dialogue_types(panel_image, tmp_path):
    output = tmp_path / "all_types.png"

    dialogue = [
        PanelDialogue(text="Hello!", dialogue_type=DialogueType.SPEECH),
        PanelDialogue(text="I wonder...", dialogue_type=DialogueType.THOUGHT),
        PanelDialogue(text="Meanwhile...", dialogue_type=DialogueType.NARRATION),
        PanelDialogue(text="Be quiet.", dialogue_type=DialogueType.WHISPER),
        PanelDialogue(text="Stop!", dialogue_type=DialogueType.SHOUT),
    ]

    result = render_dialogue_on_panel(
        str(panel_image), dialogue, str(output)
    )

    assert Path(result).is_file()


def test_long_dialogue_is_wrapped(panel_image, tmp_path):
    output = tmp_path / "long_dialogue.png"

    dialogue = [
        PanelDialogue(
            text="This is a very long dialogue that should automatically "
                 "wrap into multiple lines inside the speech bubble.",
        )
    ]

    result = render_dialogue_on_panel(
        str(panel_image), dialogue, str(output)
    )

    assert Path(result).is_file()


def test_empty_dialogue_copies_panel(panel_image, tmp_path):
    output = tmp_path / "empty.png"

    result = render_dialogue_on_panel(
        str(panel_image), [], str(output)
    )

    assert Path(result).is_file()


def test_original_panel_is_not_modified(panel_image, tmp_path):
    original_before = panel_image.read_bytes()
    output = tmp_path / "rendered.png"

    render_dialogue_on_panel(
        str(panel_image),
        [PanelDialogue(text="Original image stays safe.")],
        str(output),
    )

    assert panel_image.read_bytes() == original_before


def test_missing_panel_image_raises_error(tmp_path):
    with pytest.raises(DialogueRenderingError):
        render_dialogue_on_panel(
            str(tmp_path / "missing.png"),
            [],
            str(tmp_path / "output.png"),
        )


def test_invalid_font_size_raises_error(panel_image, tmp_path):
    with pytest.raises(DialogueRenderingError):
        render_dialogue_on_panel(
            str(panel_image),
            [],
            str(tmp_path / "output.png"),
            font_size=200,
        )


def test_invalid_bubble_width_ratio_raises_error(panel_image, tmp_path):
    with pytest.raises(DialogueRenderingError):
        render_dialogue_on_panel(
            str(panel_image),
            [],
            str(tmp_path / "output.png"),
            max_bubble_width_ratio=1.5,
        )
