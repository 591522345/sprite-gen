"""Background removal: primary rembg, fallback chroma-key."""

from io import BytesIO

from PIL import Image
from rembg import remove


def remove_background_rembg(image: Image.Image) -> Image.Image:
    """Remove background using rembg. Returns RGBA image."""
    input_bytes = BytesIO()
    image.save(input_bytes, format="PNG")
    input_bytes.seek(0)

    output_bytes = remove(input_bytes.read())
    return Image.open(BytesIO(output_bytes)).convert("RGBA")


def remove_background_chroma(
    image: Image.Image,
    threshold: int = 30,
) -> Image.Image:
    """Fallback: remove solid-color background by sampling corners.

    Assumes the sprite is centered and the background is a flat color.
    Samples the four corners of the image to determine the background color,
    then makes pixels close to that color transparent.
    """
    rgba = image.convert("RGBA")
    w, h = rgba.size

    # Sample corner pixels to determine background color
    corners = [
        rgba.getpixel((0, 0)),
        rgba.getpixel((w - 1, 0)),
        rgba.getpixel((0, h - 1)),
        rgba.getpixel((w - 1, h - 1)),
    ]
    bg_r = sum(c[0] for c in corners) // 4
    bg_g = sum(c[1] for c in corners) // 4
    bg_b = sum(c[2] for c in corners) // 4

    new_data = []
    for pixel in rgba.getdata():
        r, g, b, a = pixel
        if (
            abs(r - bg_r) < threshold
            and abs(g - bg_g) < threshold
            and abs(b - bg_b) < threshold
        ):
            new_data.append((r, g, b, 0))
        else:
            new_data.append(pixel)

    rgba.putdata(new_data)
    return rgba


def remove_background(image: Image.Image) -> Image.Image:
    """Remove background. Tries rembg first, falls back to chroma-key."""
    try:
        return remove_background_rembg(image)
    except Exception:
        return remove_background_chroma(image)
