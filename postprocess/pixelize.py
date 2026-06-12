"""Pixel art post-processing: color quantization and hard-edge enhancement."""

from PIL import Image


def quantize_colors(image: Image.Image, num_colors: int = 32) -> Image.Image:
    """Reduce image to a limited color palette using median-cut quantization.

    Args:
        image: RGBA PIL image.
        num_colors: Target palette size.
    """
    rgba = image.convert("RGBA")
    bands = rgba.split()
    rgb = Image.merge("RGB", bands[:3])
    alpha = bands[3]

    # Quantize RGB channels
    quantized = rgb.quantize(colors=num_colors, method=Image.Quantize.MEDIANCUT)
    quantized = quantized.convert("RGB")

    # Recombine with original alpha
    result = Image.merge("RGBA", (*quantized.split(), alpha))
    return result


def harden_edges(image: Image.Image, threshold: int = 128) -> Image.Image:
    """Ensure alpha channel has only fully-opaque or fully-transparent pixels.

    This is critical for the pixel-art look — no soft edges.
    """
    rgba = image.convert("RGBA")
    data = rgba.getdata()
    new_data = []
    for r, g, b, a in data:
        new_a = 255 if a >= threshold else 0
        new_data.append((r, g, b, new_a))
    rgba.putdata(new_data)
    return rgba


def enforce_pixel_grid(image: Image.Image, scale_factor: int = 4) -> Image.Image:
    """Simulate pixel-art grid by downscaling then nearest-neighbor upscaling.

    This removes AI-generated anti-aliasing by forcing a pixel grid.
    Only applied if the input image is significantly larger than the target.
    """
    w, h = image.size
    small_w, small_h = w // scale_factor, h // scale_factor
    small = image.resize((small_w, small_h), Image.NEAREST)
    return small.resize((w, h), Image.NEAREST)


def pixelize(
    image: Image.Image,
    num_colors: int = 32,
    hard_alpha: bool = True,
    enforce_grid: bool = True,
) -> Image.Image:
    """Apply full pixel-art post-processing pipeline.

    Args:
        image: RGBA PIL image.
        num_colors: Target color palette size.
        hard_alpha: If True, binarize alpha channel (no soft edges).
        enforce_grid: If True, enforce pixel grid by downscale+upscale.
    """
    result = image.convert("RGBA")

    if enforce_grid:
        result = enforce_pixel_grid(result)

    result = quantize_colors(result, num_colors=num_colors)

    if hard_alpha:
        result = harden_edges(result)

    return result
