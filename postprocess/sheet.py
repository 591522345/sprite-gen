"""Sprite sheet assembly and animated GIF preview."""

from typing import List, Tuple

from PIL import Image


def assemble_sprite_sheet(
    frames: List[Tuple[str, Image.Image]],
    directions: List[str],
    frames_per_direction: int,
    frame_size: int,
    padding: int = 0,
) -> Image.Image:
    """Assemble frames into a sprite sheet.

    Layout: rows = directions, columns = frames.
    Direction order must match the directions list.

    Args:
        frames: List of (label, PIL Image) tuples. Label format: "DIR_FRAMENUM".
        directions: Ordered direction codes, e.g. ["S","SW","W",...].
        frames_per_direction: Number of frames per direction.
        frame_size: Size of each square frame in pixels.
        padding: Pixels between frames (0 for pixel art).

    Returns:
        PIL Image of the complete sprite sheet.
    """
    cell = frame_size + padding
    sheet_w = frames_per_direction * cell - padding
    sheet_h = len(directions) * cell - padding

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    # Build lookup: {("S", 1): image, ...}
    frame_map = {}
    for label, img in frames:
        parts = label.rsplit("_", 1)
        if len(parts) == 2:
            dir_code = parts[0]
            try:
                frame_num = int(parts[1])
            except ValueError:
                continue
            frame_map[(dir_code, frame_num)] = img

    for dir_idx, direction in enumerate(directions):
        for frame_num in range(1, frames_per_direction + 1):
            img = frame_map.get((direction, frame_num))
            if img is None:
                continue
            img_resized = img.resize((frame_size, frame_size), Image.NEAREST)
            x = (frame_num - 1) * cell
            y = dir_idx * cell
            sheet.paste(img_resized, (x, y), img_resized)

    return sheet


def create_preview_gif(
    frames: List[Image.Image],
    output_path: str,
    duration_ms: int = 120,
) -> None:
    """Create an animated GIF from a list of frames.

    Args:
        frames: List of PIL Images (should be RGBA, all same size).
        output_path: Path to save the GIF.
        duration_ms: Duration per frame in milliseconds.
    """
    import imageio

    imageio.mimsave(
        output_path,
        frames,
        duration=duration_ms / 1000.0,
        loop=0,
    )
