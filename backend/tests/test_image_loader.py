import pytest

from app.services import image_loader
from app.services.image_loader import (
    ImageLoadingError,
    load_comic_page_image,
)


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8\xff"
WEBP_SIGNATURE = b"RIFF\x04\x00\x00\x00WEBP"


def test_load_valid_png(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "page_0001.png"
    image_path.write_bytes(PNG_SIGNATURE + b"test-image-data")

    result = load_comic_page_image(
        image_path,
        processed_root=image_dir,
    )

    assert result.mime_type == "image/png"
    assert result.filename == "page_0001.png"
    assert result.data.startswith(PNG_SIGNATURE)


def test_load_valid_jpeg(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "page.jpg"
    image_path.write_bytes(JPEG_SIGNATURE + b"test-image-data")

    result = load_comic_page_image(
        image_path,
        processed_root=image_dir,
    )

    assert result.mime_type == "image/jpeg"


def test_load_valid_webp(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "page.webp"
    image_path.write_bytes(WEBP_SIGNATURE + b"test-image-data")

    result = load_comic_page_image(
        image_path,
        processed_root=image_dir,
    )

    assert result.mime_type == "image/webp"


def test_reject_missing_image(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            image_dir / "missing.png",
            processed_root=image_dir,
        )


def test_reject_unsupported_format(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "page.gif"
    image_path.write_bytes(b"GIF89a")

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            image_path,
            processed_root=image_dir,
        )


def test_reject_invalid_image_signature(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "fake.png"
    image_path.write_bytes(b"not-a-png-file")

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            image_path,
            processed_root=image_dir,
        )


def test_reject_empty_image(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    image_path = image_dir / "empty.png"
    image_path.write_bytes(b"")

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            image_path,
            processed_root=image_dir,
        )


def test_reject_oversized_image(tmp_path, monkeypatch):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    monkeypatch.setattr(
        image_loader,
        "MAX_IMAGE_SIZE",
        10,
    )

    image_path = image_dir / "large.png"
    image_path.write_bytes(PNG_SIGNATURE + b"too-large-image")

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            image_path,
            processed_root=image_dir,
        )


def test_reject_path_outside_processed_directory(tmp_path):
    image_dir = tmp_path / "processed"
    image_dir.mkdir()

    outside_path = tmp_path / "outside.png"
    outside_path.write_bytes(PNG_SIGNATURE + b"test-data")

    with pytest.raises(ImageLoadingError):
        load_comic_page_image(
            outside_path,
            processed_root=image_dir,
        )
