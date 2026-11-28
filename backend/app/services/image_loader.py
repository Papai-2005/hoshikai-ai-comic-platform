from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

PROCESSED_DIRECTORY = (
    PROJECT_ROOT / "uploads" / "processed"
)

MAX_IMAGE_SIZE = 20 * 1024 * 1024

SUPPORTED_IMAGES = {
    ".png": {
        "mime_type": "image/png",
        "signature": lambda data: data.startswith(
            b"\x89PNG\r\n\x1a\n"
        ),
    },
    ".jpg": {
        "mime_type": "image/jpeg",
        "signature": lambda data: data.startswith(
            b"\xff\xd8\xff"
        ),
    },
    ".jpeg": {
        "mime_type": "image/jpeg",
        "signature": lambda data: data.startswith(
            b"\xff\xd8\xff"
        ),
    },
    ".webp": {
        "mime_type": "image/webp",
        "signature": lambda data: (
            len(data) >= 12
            and data[:4] == b"RIFF"
            and data[8:12] == b"WEBP"
        ),
    },
}


class ImageLoadingError(Exception):
    """Raised when a comic page image cannot be loaded."""


@dataclass(frozen=True)
class LoadedImage:
    """Validated image data ready for a vision provider."""

    data: bytes
    mime_type: str
    filename: str
    size_bytes: int


def load_comic_page_image(
    image_path: str | Path,
    processed_root: Path | None = None,
) -> LoadedImage:
    """Validate and load an image from processed comic uploads."""

    processed_root = Path(
        processed_root or PROCESSED_DIRECTORY
    ).resolve()

    supplied_path = Path(image_path)

    if supplied_path.is_absolute():
        resolved_path = supplied_path.resolve()
    else:
        resolved_path = (
            PROJECT_ROOT / supplied_path
        ).resolve()

    # Restrict access to the processed uploads directory.
    try:
        resolved_path.relative_to(processed_root)
    except ValueError as error:
        raise ImageLoadingError(
            "Image must be located inside processed uploads."
        ) from error

    if not resolved_path.is_file():
        raise ImageLoadingError(
            "Comic page image does not exist."
        )

    extension = resolved_path.suffix.lower()
    image_info = SUPPORTED_IMAGES.get(extension)

    if image_info is None:
        raise ImageLoadingError(
            "Unsupported image format. "
            "Use PNG, JPEG or WebP."
        )

    size_bytes = resolved_path.stat().st_size

    if size_bytes == 0:
        raise ImageLoadingError(
            "Image file is empty."
        )

    if size_bytes > MAX_IMAGE_SIZE:
        raise ImageLoadingError(
            "Image exceeds the maximum allowed size of 20 MB."
        )

    image_data = resolved_path.read_bytes()

    if not image_info["signature"](image_data):
        raise ImageLoadingError(
            "Image contents do not match the file extension."
        )

    return LoadedImage(
        data=image_data,
        mime_type=image_info["mime_type"],
        filename=resolved_path.name,
        size_bytes=size_bytes,
    )
