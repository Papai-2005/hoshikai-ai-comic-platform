import asyncio

import pytest

from app.ai.providers.mock_vision import MockVisionProvider
from app.ai.schemas.vision import VisionAnalysisRequest
from app.services.vision_analysis import (
    ComicVisionAnalysisError,
    analyze_comic_page,
)


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_analyze_comic_page_with_mock_provider(
    tmp_path,
    monkeypatch,
):
    image_dir = tmp_path / "processed" / "comic-123"
    image_dir.mkdir(parents=True)

    image_path = image_dir / "page_0001.png"
    image_path.write_bytes(
        PNG_SIGNATURE + b"sample-image-data"
    )

    from app.services import vision_analysis

    monkeypatch.setattr(
        vision_analysis,
        "load_comic_page_image",
        lambda image_path: __import__(
            "app.services.image_loader",
            fromlist=["load_comic_page_image"],
        ).load_comic_page_image(
            image_path,
            processed_root=tmp_path / "processed",
        ),
    )

    request = VisionAnalysisRequest(
        image_path=str(image_path),
        page_number=1,
        extracted_text="A hero enters the city.",
    )

    result = asyncio.run(
        analyze_comic_page(
            request=request,
            provider=MockVisionProvider(),
        )
    )

    assert result.page_number == 1
    assert result.provider == "mock"
    assert result.model == "mock-vision-v1"
    assert result.scene_description
    assert any(
        "page_0001.png" in observation
        for observation in result.additional_observations
    )


def test_analysis_rejects_invalid_image():
    request = VisionAnalysisRequest(
        image_path="uploads/processed/missing.png",
        page_number=1,
    )

    with pytest.raises(ComicVisionAnalysisError):
        asyncio.run(
            analyze_comic_page(
                request=request,
                provider=MockVisionProvider(),
            )
        )
