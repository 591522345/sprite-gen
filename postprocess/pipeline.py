"""Post-process pipeline: wire background removal → crop → scale → pixelize."""

from io import BytesIO

from PIL import Image

from .background import remove_background
from .pixelize import pixelize


def crop_to_content(image: Image.Image, padding: int = 2) -> Image.Image:
    """Crop image to the non-transparent bounding box."""
    bbox = image.getbbox()
    if bbox is None:
        return image
    left = max(0, bbox[0] - padding)
    upper = max(0, bbox[1] - padding)
    right = min(image.width, bbox[2] + padding)
    lower = min(image.height, bbox[3] + padding)
    return image.crop((left, upper, right, lower))


def scale_and_center(
    image: Image.Image,
    target_size: int,
    anchor_bottom: bool = True,
) -> Image.Image:
    """Scale image to fit within target_size×target_size, centered.

    Args:
        image: RGBA image (already cropped to content).
        target_size: Target square size in pixels.
        anchor_bottom: If True, align to bottom (foot alignment for RPG sprites).

    Returns:
        target_size × target_size RGBA image.
    """
    w, h = image.size
    scale = (target_size - 2) / max(w, h)
    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))
    scaled = image.resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))

    x_offset = (target_size - new_w) // 2

    if anchor_bottom:
        y_offset = target_size - new_h - 1
    else:
        y_offset = (target_size - new_h) // 2

    canvas.paste(scaled, (x_offset, y_offset), scaled)
    return canvas


def process_single_frame(
    image_bytes: bytes,
    target_size: int,
    num_colors: int = 32,
) -> Image.Image:
    """Full post-process pipeline for a single frame.

    API raw bytes → transparent RGBA → cropped → scaled → pixelized.

    Args:
        image_bytes: Raw image bytes from API.
        target_size: Target square size in pixels (e.g. 48).
        num_colors: Color palette size for quantization.

    Returns:
        Processed PIL Image (RGBA, target_size × target_size).
    """
    # Load
    image = Image.open(BytesIO(image_bytes)).convert("RGBA")

    # Background removal
    image = remove_background(image)

    # Crop to content
    image = crop_to_content(image)

    # Scale and center (foot-anchored)
    image = scale_and_center(image, target_size, anchor_bottom=True)

    # Pixelize
    image = pixelize(image, num_colors=num_colors)

    return image
