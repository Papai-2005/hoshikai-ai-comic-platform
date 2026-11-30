
from pathlib import Path

from app.ai.image_base import ImageGenerationProvider
from app.ai.schemas.image_generation import ImageGenerationRequest
from app.ai.schemas.panel import ComicPanel
from app.ai.schemas.visual_reference import VisualConsistencyContext
from app.services.panel_prompt import build_panel_prompt


async def generate_panel_image(
    panel: ComicPanel,
    visual_context: VisualConsistencyContext,
    provider: ImageGenerationProvider,
    output_dir: str | Path,
):
    """Generate one comic panel using the configured image provider."""

    prompt = build_panel_prompt(panel, visual_context)

    request = ImageGenerationRequest(
        prompt=prompt,
        width=1024,
        height=1024,
    )

    result = await provider.generate_image(request)

    image_path = Path(result.image_path)

    if not image_path.is_file():
        raise RuntimeError(
            f"Image provider returned a missing file: {image_path}"
        )

    return {
        "panel_number": panel.panel_number,
        "image_path": str(image_path.resolve()),
        "provider": result.provider,
        "model": result.model,
        "prompt": prompt,
    }


async def generate_chapter_panel_images(
    panels: list[ComicPanel],
    visual_context: VisualConsistencyContext,
    provider: ImageGenerationProvider,
    output_dir: str | Path,
):
    """Generate chapter panels individually and preserve successful results."""

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    results = []
    failures = []

    for panel in panels:
        try:
            result = await generate_panel_image(
                panel=panel,
                visual_context=visual_context,
                provider=provider,
                output_dir=destination,
            )
            results.append(result)

        except Exception as exc:
            failures.append({
                "panel_number": panel.panel_number,
                "error": str(exc),
            })

    return {
        "total_panels": len(panels),
        "successful_panels": len(results),
        "failed_panels": len(failures),
        "results": results,
        "failures": failures,
    }
