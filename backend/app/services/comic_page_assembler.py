
import math
from pathlib import Path
from typing import Union

from PIL import Image, ImageDraw, ImageOps


class ComicPageAssemblyError(Exception):
    pass


PanelInput = Union[str, Path, dict]


def _normalise_panel_images(panel_images):
    if not panel_images:
        raise ComicPageAssemblyError("No panel images provided.")

    if all(isinstance(item, dict) for item in panel_images):
        panel_images = sorted(
            panel_images,
            key=lambda item: item.get("panel_number", 0),
        )

    normalised = []

    for index, item in enumerate(panel_images, start=1):
        if isinstance(item, dict):
            image_path = item.get("image_path")
            panel_number = item.get("panel_number", index)
        else:
            image_path = item
            panel_number = index

        if not image_path:
            raise ComicPageAssemblyError(
                f"Missing image path for panel {index}."
            )

        path = Path(image_path)

        if not path.is_file():
            raise ComicPageAssemblyError(
                f"Panel image does not exist: {path}"
            )

        normalised.append((int(panel_number), path))

    return normalised


def assemble_comic_pages(
    panel_images: list[PanelInput],
    output_dir: str,
    chapter_number: int,
    page_width: int = 1654,
    page_height: int = 2339,
    columns: int = 2,
    panels_per_page: int = 4,
    margin: int = 80,
    gutter: int = 24,
    background_color: tuple = (255, 255, 255),
    border_width: int = 3,
):
    """
    Assemble dialogue-rendered panel images into sequential comic pages.

    Returns page metadata including image paths and panel numbers.
    """

    if chapter_number < 1:
        raise ComicPageAssemblyError(
            "Chapter number must be at least 1."
        )

    if page_width < 1 or page_height < 1:
        raise ComicPageAssemblyError("Invalid page dimensions.")

    if columns < 1 or panels_per_page < 1:
        raise ComicPageAssemblyError("Invalid panel grid configuration.")

    if panels_per_page > 20:
        raise ComicPageAssemblyError(
            "Maximum 20 panels per page are supported."
        )

    if margin < 0 or gutter < 0 or border_width < 0:
        raise ComicPageAssemblyError(
            "Margin, gutter, and border width cannot be negative."
        )

    if (
        not isinstance(background_color, tuple)
        or len(background_color) != 3
        or any(not isinstance(value, int) or not 0 <= value <= 255
               for value in background_color)
    ):
        raise ComicPageAssemblyError(
            "Background color must be an RGB tuple."
        )

    rows = math.ceil(panels_per_page / columns)

    available_width = (
        page_width - 2 * margin - (columns - 1) * gutter
    )

    available_height = (
        page_height - 2 * margin - (rows - 1) * gutter
    )

    cell_width = available_width // columns
    cell_height = available_height // rows

    if cell_width <= 0 or cell_height <= 0:
        raise ComicPageAssemblyError(
            "Page dimensions are too small for the selected layout."
        )

    panels = _normalise_panel_images(panel_images)

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    pages = []

    for page_index in range(0, len(panels), panels_per_page):
        page_number = (page_index // panels_per_page) + 1
        current_panels = panels[
            page_index:page_index + panels_per_page
        ]

        page = Image.new(
            "RGB",
            (page_width, page_height),
            background_color,
        )

        draw = ImageDraw.Draw(page)
        page_panel_numbers = []

        for panel_index, (panel_number, image_path) in enumerate(
            current_panels
        ):
            column = panel_index % columns
            row = panel_index // columns

            x = margin + column * (cell_width + gutter)
            y = margin + row * (cell_height + gutter)

            bounds = (
                x,
                y,
                x + cell_width,
                y + cell_height,
            )

            try:
                with Image.open(image_path) as source:
                    panel = source.convert("RGB")

                fitted = ImageOps.contain(
                    panel,
                    (cell_width, cell_height),
                    method=Image.Resampling.LANCZOS,
                )

                paste_x = x + (cell_width - fitted.width) // 2
                paste_y = y + (cell_height - fitted.height) // 2

                page.paste(fitted, (paste_x, paste_y))

                if border_width:
                    draw.rectangle(
                        (
                            x,
                            y,
                            x + cell_width - 1,
                            y + cell_height - 1,
                        ),
                        outline=(20, 20, 20),
                        width=border_width,
                    )

                page_panel_numbers.append(panel_number)

            except Exception as exc:
                raise ComicPageAssemblyError(
                    f"Failed to assemble panel {panel_number}: {exc}"
                ) from exc

        filename = (
            f"chapter_{chapter_number:02d}_"
            f"page_{page_number:03d}.png"
        )

        output_path = destination / filename
        temporary_path = output_path.with_name(
            output_path.stem + ".tmp.png"
        )

        try:
            page.save(temporary_path, format="PNG")
            temporary_path.replace(output_path)
        except OSError as exc:
            temporary_path.unlink(missing_ok=True)
            raise ComicPageAssemblyError(
                f"Failed to save comic page: {exc}"
            ) from exc
        finally:
            page.close()

        pages.append({
            "page_number": page_number,
            "image_path": str(output_path.resolve()),
            "panel_numbers": page_panel_numbers,
        })

    return {
        "chapter_number": chapter_number,
        "total_panels": len(panels),
        "total_pages": len(pages),
        "pages": pages,
    }


def export_comic_pdf(
    page_images: list[PanelInput],
    output_path: str,
    dpi: int = 150,
):
    """
    Export assembled comic pages into a multi-page PDF.

    Page order follows page_number when dictionary inputs are supplied.
    """

    if not page_images:
        raise ComicPageAssemblyError(
            "No comic pages provided for PDF export."
        )

    if not 72 <= dpi <= 600:
        raise ComicPageAssemblyError(
            "PDF DPI must be between 72 and 600."
        )

    normalised = _normalise_panel_images(page_images)

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = destination.with_name(
        destination.stem + ".tmp.pdf"
    )

    images = []

    try:
        for _, image_path in normalised:
            with Image.open(image_path) as source:
                images.append(source.convert("RGB"))

        images[0].save(
            temporary_path,
            format="PDF",
            save_all=True,
            append_images=images[1:],
            resolution=dpi,
        )

        temporary_path.replace(destination)

        return {
            "pdf_path": str(destination.resolve()),
            "total_pages": len(images),
            "dpi": dpi,
        }

    except Exception as exc:
        temporary_path.unlink(missing_ok=True)

        if isinstance(exc, ComicPageAssemblyError):
            raise

        raise ComicPageAssemblyError(
            f"Failed to export comic PDF: {exc}"
        ) from exc

    finally:
        for image in images:
            image.close()
