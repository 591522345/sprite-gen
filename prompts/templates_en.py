"""English prompt templates for OpenAI image API."""

from .ir import Direction, FrameSpec, CharacterSpec

DIRECTION_EN = {
    Direction.S:  "facing down, front view",
    Direction.SW: "facing bottom-left, three-quarter view",
    Direction.W:  "facing left, side profile",
    Direction.NW: "facing top-left, three-quarter back view",
    Direction.N:  "facing up, back view",
    Direction.NE: "facing top-right, three-quarter back view",
    Direction.E:  "facing right, side profile",
    Direction.SE: "facing bottom-right, three-quarter view",
}

FRAME_EN = {
    1: "standing idle pose, feet together",
    2: "right foot stepping forward, left arm swinging forward naturally",
    3: "body weight on right foot, mid-stride",
    4: "right foot planted, body centered, transition pose",
    5: "left foot stepping forward, right arm swinging forward naturally",
    6: "body weight on left foot, mid-stride",
    7: "left foot planted, transition pose",
    8: "returning to standing idle pose",
}

STYLE_EN = (
    "pixel art sprite for top-down RPG game, {size}x{size} pixel grid, "
    "limited color palette, hard pixel edges, no anti-aliasing, "
    "solid flat background color for easy removal, "
    "single character centered in frame, no other objects"
)


def build_prompt_en(character: CharacterSpec, frame: FrameSpec) -> str:
    """Build an English prompt for a single frame."""
    direction_text = DIRECTION_EN.get(frame.direction, "front view")
    frame_text = FRAME_EN.get(frame.frame_number, "standing idle pose")
    style_text = STYLE_EN.format(size=character.size_px)

    return (
        f"{style_text}. "
        f"Character: {character.description_en}. "
        f"Direction: {direction_text}. "
        f"Action: {frame_text}."
    )
