
import asyncio
import struct

import pytest

from app.ai.providers.mock_image import MockImageGenerationProvider
from app.ai.schemas.image_generation import (
    ImageFormat,
    ImageGenerationRequest,
)


def test_mock_provider_generates_valid_png(tmp_path):
    provider = MockImageGenerationProvider(output_dir=tmp_path)

    request = ImageGenerationRequest(
        prompt="A manga warrior standing in a forest.",
        width=256,
        height=256,
        seed=42,
    )

    result = asyncio.run(provider.generate_image(request))

    image_path = tmp_path / result.image_path.split("/")[-1]

    assert image_path.exists()
    assert image_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert result.provider == "mock-image"
    assert result.format == ImageFormat.PNG
    assert result.width == 256
    assert result.height == 256

    image_data = image_path.read_bytes()
    width, height = struct.unpack(">II", image_data[16:24])

    assert width == 256
    assert height == 256


def test_mock_provider_rejects_jpeg(tmp_path):
    provider = MockImageGenerationProvider(output_dir=tmp_path)

    request = ImageGenerationRequest(
        prompt="A manga character.",
        format=ImageFormat.JPEG,
    )

    with pytest.raises(ValueError, match="PNG only"):
        asyncio.run(provider.generate_image(request))


def test_mock_provider_creates_output_directory(tmp_path):
    output_dir = tmp_path / "generated" / "panels"
    provider = MockImageGenerationProvider(output_dir=output_dir)

    request = ImageGenerationRequest(
        prompt="A manga city at night.",
        width=256,
        height=256,
    )

    asyncio.run(provider.generate_image(request))

    assert output_dir.exists()
    assert len(list(output_dir.glob("*.png"))) == 1

