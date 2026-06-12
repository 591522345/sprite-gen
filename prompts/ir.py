"""Intermediate representation for sprite generation prompts."""

from dataclasses import dataclass
from enum import Enum
from typing import List


class Direction(Enum):
    S = "S"    # 朝下 / facing down
    SW = "SW"  # 左下 / bottom-left
    W = "W"    # 朝左 / facing left
    NW = "NW"  # 左上 / top-left
    N = "N"    # 朝上 / facing up
    NE = "NE"  # 右上 / top-right
    E = "E"    # 朝右 / facing right
    SE = "SE"  # 右下 / bottom-right


class OutputFormat(Enum):
    FRAMES = "frames"
    SHEET = "sheet"
    BOTH = "both"


@dataclass
class CharacterSpec:
    """User's character description, kept identical across all frames."""
    description_cn: str   # Original Chinese description
    description_en: str   # English translation (for OpenAI)
    size_px: int = 48     # Frame size in pixels


@dataclass
class FrameSpec:
    """A single frame: direction + frame number within walking cycle."""
    direction: Direction
    frame_number: int     # 1-based, 1..frames_per_direction
    total_frames: int     # Total frames per direction (e.g. 8)


@dataclass
class GenerationConfig:
    """Full generation configuration."""
    character: CharacterSpec
    directions: List[Direction]
    frames_per_direction: int
    output_format: OutputFormat
    api: str  # "openai" or "jimeng"


def expand_jobs(config: GenerationConfig) -> List[FrameSpec]:
    """Expand config into a flat list of frame generation jobs."""
    jobs = []
    for direction in config.directions:
        for frame_num in range(1, config.frames_per_direction + 1):
            jobs.append(FrameSpec(
                direction=direction,
                frame_number=frame_num,
                total_frames=config.frames_per_direction,
            ))
    return jobs
