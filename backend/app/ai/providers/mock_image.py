
import asyncio
import hashlib
import struct
import zlib
from pathlib import Path

from app.ai.image_base import ImageGenerationProvider
from app.ai.schemas.image_generation import (
    ImageFormat,
    ImageGenerationRequest,
    ImageGenerationResult,
)


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return (
        struct.pack(">I", len(data))
        + chunk
        + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)
    )


def _create_placeholder_png(
    width: int,
    height: int,
    prompt: str,
) -> bytes:
    digest = hashlib.sha256(prompt.encode("utf-8")).digest()

    base_r = 40 + digest[0] % 150
    base_g = 40 + digest[1] % 150
    base_b = 40 + digest[2] % 150

    rows = bytearray()

    for y in range(height):
        rows.append(0)  # PNG filter: None

        for x in range(width):
            variation = ((x + y) // 32) % 25
            rows.extend((
                min(255, base_r + variation),
                min(255, base_g + variation),
                min(255, base_b + variation),
            ))

    header = struct.pack(
        ">2I5B",
        width,
        height,
        8,  # Bit depth
        2,  # RGB color type
        0,
        0,
        0,
    )

    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", header)
        + _png_chunk(b"IDAT", zlib.compress(bytes(rows)))
        + _png_chunk(b"IEND", b"")
    )


class MockImageGenerationProvider(ImageGenerationProvider):
    """Local placeholder image provider for development and testing."""

    provider_name = "mock-image"

    def __init__(
        self,
        output_dir: str | Path = "backend/storage/generated_images",
    ):
        self.output_dir = Path(output_dir)

    async def generate_image(
        self,
        request: ImageGenerationRequest,
    ) -> ImageGenerationResult:
        if request.format != ImageFormat.PNG:
            raise ValueError(
                "Mock image provider currently supports PNG only."
            )

        self.output_dir.mkdir(parents=True, exist_ok=True)

        image_bytes = await asyncio.to_thread(
            _create_placeholder_png,
            request.width,
            request.height,
            request.prompt,
        )

        filename_hash = hashlib.sha256(
            (
                request.prompt
                + str(request.seed)
                + str(request.width)
                + str(request.height)
            ).encode("utf-8")
        ).hexdigest()[:16]

        image_path = self.output_dir / f"panel_{filename_hash}.png"

        await asyncio.to_thread(image_path.write_bytes, image_bytes)

        return ImageGenerationResult(
            image_path=str(image_path.resolve()),
            format=ImageFormat.PNG,
            width=request.width,
            height=request.height,
            seed=request.seed,
            provider=self.provider_name,
            model="local-placeholder",
        )
