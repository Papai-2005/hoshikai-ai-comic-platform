
from pathlib import Path
from math import cos, sin, pi
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from app.ai.schemas.panel import PanelDialogue, DialogueType


class DialogueRenderingError(Exception):
    pass


def _load_font(font_path: Optional[str], font_size: int):
    candidates = [
        font_path,
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, font_size)
            except OSError:
                continue

    return ImageFont.load_default()


def _wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        candidate = f"{current_line} {word}".strip()

        if font.getlength(candidate) <= max_width:
            current_line = candidate
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines or [""]


def _draw_dashed_ellipse(draw, bounds, fill, width=3):
    x1, y1, x2, y2 = bounds
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    rx = (x2 - x1) / 2
    ry = (y2 - y1) / 2

    for start in range(0, 360, 24):
        end = start + 14
        points = [
            (
                cx + rx * cos(angle * pi / 180),
                cy + ry * sin(angle * pi / 180),
            )
            for angle in range(start, end + 1, 3)
        ]
        draw.line(points, fill=fill, width=width)


def _draw_shout_bubble(draw, bounds, fill, outline, width=3):
    x1, y1, x2, y2 = bounds
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    rx = (x2 - x1) / 2
    ry = (y2 - y1) / 2

    points = []

    for index in range(32):
        angle = 2 * pi * index / 32
        radius = 1.0 if index % 2 == 0 else 0.88
        points.append((
            cx + rx * radius * cos(angle),
            cy + ry * radius * sin(angle),
        ))

    draw.polygon(points, fill=fill)
    draw.line(points + [points[0]], fill=outline, width=width)


def _draw_thought_bubble(draw, bounds, fill, outline, width=3):
    draw.ellipse(bounds, fill=fill, outline=outline, width=width)

    x1, y1, x2, y2 = bounds
    tail_x = x1 + (x2 - x1) * 0.25
    tail_y = y2

    draw.ellipse(
        (tail_x - 7, tail_y + 7, tail_x + 7, tail_y + 21),
        fill=fill,
        outline=outline,
        width=2,
    )
    draw.ellipse(
        (tail_x - 3, tail_y + 25, tail_x + 5, tail_y + 33),
        fill=fill,
        outline=outline,
        width=2,
    )


def _draw_bubble(draw, bounds, dialogue_type):
    white = (255, 255, 255)
    black = (20, 20, 20)

    if dialogue_type == DialogueType.NARRATION:
        draw.rounded_rectangle(
            bounds,
            radius=8,
            fill=(255, 248, 210),
            outline=black,
            width=3,
        )

    elif dialogue_type == DialogueType.THOUGHT:
        _draw_thought_bubble(draw, bounds, white, black)

    elif dialogue_type == DialogueType.WHISPER:
        draw.ellipse(bounds, fill=white)
        _draw_dashed_ellipse(draw, bounds, black)

    elif dialogue_type == DialogueType.SHOUT:
        _draw_shout_bubble(draw, bounds, white, black)

    else:
        draw.ellipse(bounds, fill=white, outline=black, width=3)


def render_dialogue_on_panel(
    image_path: str,
    dialogue: list[PanelDialogue],
    output_path: str,
    font_path: Optional[str] = None,
    font_size: int = 24,
    padding: int = 18,
    max_bubble_width_ratio: float = 0.65,
):
    """
    Render dialogue onto a panel image without modifying the original.

    Returns the absolute path of the rendered image.
    """
    source = Path(image_path)
    destination = Path(output_path)

    if not source.is_file():
        raise DialogueRenderingError(
            f"Panel image does not exist: {source}"
        )

    if font_size < 8 or font_size > 100:
        raise DialogueRenderingError("Font size must be between 8 and 100.")

    if not 0.2 <= max_bubble_width_ratio <= 0.9:
        raise DialogueRenderingError(
            "Bubble width ratio must be between 0.2 and 0.9."
        )

    try:
        with Image.open(source) as original:
            image = original.convert("RGB")

        if not dialogue:
            destination.parent.mkdir(parents=True, exist_ok=True)
            image.save(destination, format="PNG")
            return str(destination.resolve())

        draw = ImageDraw.Draw(image)
        width, height = image.size

        font = _load_font(font_path, font_size)
        text_color = (15, 15, 15)
        bubble_fill = (255, 255, 255)

        margin = max(12, int(min(width, height) * 0.025))
        gap = max(10, int(font_size * 0.6))
        max_bubble_width = int(width * max_bubble_width_ratio)

        slots = [
            ("left", "top"),
            ("right", "top"),
            ("left", "bottom"),
            ("right", "bottom"),
        ]

        for index, item in enumerate(dialogue):
            if not item.text.strip():
                continue

            lines = _wrap_text(
                item.text.strip(),
                font,
                max_bubble_width - padding * 2,
            )

            line_height = font_size + 8
            text_width = max(
                font.getlength(line) for line in lines
            )

            bubble_width = min(
                max_bubble_width,
                int(text_width + padding * 2),
            )
            bubble_height = int(
                len(lines) * line_height + padding * 2
            )

            side, vertical = slots[index % len(slots)]

            x = (
                margin
                if side == "left"
                else width - margin - bubble_width
            )

            if vertical == "top":
                y = margin
            else:
                y = height - margin - bubble_height

            # Shift repeated bubbles within the same slot.
            slot_index = index // len(slots)
            y += (
                slot_index * (bubble_height + gap)
                if vertical == "top"
                else -slot_index * (bubble_height + gap)
            )

            y = max(
                margin,
                min(y, height - margin - bubble_height),
            )

            bounds = (
                x,
                y,
                x + bubble_width,
                y + bubble_height,
            )

            _draw_bubble(draw, bounds, item.dialogue_type)

            text_y = y + padding

            for line in lines:
                draw.text(
                    (x + padding, text_y),
                    line,
                    fill=text_color,
                    font=font,
                )
                text_y += line_height

        destination.parent.mkdir(parents=True, exist_ok=True)
        image.save(destination, format="PNG")

        return str(destination.resolve())

    except DialogueRenderingError:
        raise
    except Exception as exc:
        raise DialogueRenderingError(
            f"Failed to render panel dialogue: {exc}"
        ) from exc
