"""Output folder creation, file naming, and manifest generation."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from PIL import Image

from ..prompts.ir import Direction


def create_output_dir(base_dir: str, character_name: str) -> Path:
    """Create output directory: {base_dir}/{character_name}-{date}/.

    Also creates the frames/ subdirectory.
    """
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_name = character_name.strip().replace(" ", "-")[:30]
    dir_name = f"{safe_name}-{date_str}"

    out_dir = Path(base_dir) / dir_name
    out_dir.mkdir(parents=True, exist_ok=True)

    frames_dir = out_dir / "frames"
    frames_dir.mkdir(exist_ok=True)

    return out_dir


def frame_filename(direction: Direction, frame_num: int) -> str:
    """Generate frame filename: S_01.png, SW_03.png, etc."""
    return f"{direction.value}_{frame_num:02d}.png"


def save_frame(image: Image.Image, frames_dir: Path, direction: Direction, frame_num: int) -> Path:
    """Save a single frame PNG to the frames directory. Returns the saved path."""
    path = frames_dir / frame_filename(direction, frame_num)
    image.save(path, "PNG")
    return path


def save_sprite_sheet(sheet: Image.Image, out_dir: Path) -> Path:
    """Save the sprite sheet to the output directory."""
    path = out_dir / "sprite_sheet.png"
    sheet.save(path, "PNG")
    return path


def save_manifest(
    out_dir: Path,
    character_description: str,
    api: str,
    directions: List[str],
    frames_per_direction: int,
    frame_size: int,
    output_format: str,
) -> Path:
    """Save generation manifest.json."""
    manifest = {
        "character": character_description,
        "api": api,
        "directions": directions,
        "frames_per_direction": frames_per_direction,
        "frame_size_px": frame_size,
        "output_format": output_format,
        "generated_at": datetime.now().isoformat(),
    }
    path = out_dir / "manifest.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    return path
