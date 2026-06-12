#!/usr/bin/env python3
"""Sprite generation pipeline — CLI entry point.

Called by Claude Code skill to orchestrate the full generation pipeline.

Usage:
    python -m sprite_gen.main \
        --api openai \
        --character "young knight in silver armor" \
        --character-cn "穿银甲的年轻骑士" \
        --directions S,W,N,E \
        --frames 8 \
        --size 48 \
        --output-format both \
        --output-dir ./sprites
"""

import argparse
import sys
from pathlib import Path

from PIL import Image as PILImage

from .adapters.openai_image import OpenAIImageAdapter
from .adapters.jimeng import JimengAdapter
from .adapters.base import ApiAdapter
from .prompts.ir import (
    Direction,
    CharacterSpec,
    OutputFormat,
    expand_jobs,
    FrameSpec,
)
from .prompts.templates_cn import build_prompt_cn
from .prompts.templates_en import build_prompt_en
from .postprocess.pipeline import process_single_frame
from .postprocess.sheet import assemble_sprite_sheet, create_preview_gif
from .utils.output import (
    create_output_dir,
    save_frame,
    save_sprite_sheet,
    save_manifest,
    frame_filename,
)

ADAPTERS = {
    "openai": (OpenAIImageAdapter, build_prompt_en),
    "jimeng": (JimengAdapter, build_prompt_cn),
}

SKIP_EXISTING = True  # Resume support: skip already-generated frames


def parse_directions(raw: str) -> list:
    """Parse comma/space-separated direction codes like 'S,W,N,E'."""
    codes = raw.replace(",", " ").split()
    directions = []
    for code in codes:
        code = code.upper()
        if code == "ALL4":
            directions.extend([Direction.S, Direction.W, Direction.N, Direction.E])
        elif code == "ALL8":
            directions.extend([
                Direction.S, Direction.SW, Direction.W, Direction.NW,
                Direction.N, Direction.NE, Direction.E, Direction.SE,
            ])
        else:
            try:
                directions.append(Direction(code))
            except ValueError:
                print(f"Warning: unknown direction '{code}', skipping", file=sys.stderr)
    return directions


def run_generation(
    adapter: ApiAdapter,
    build_prompt,
    character: CharacterSpec,
    directions: list,
    frames_per_direction: int,
    target_size: int,
    output_dir: Path,
    output_format: OutputFormat,
) -> int:
    """Run the full generation + post-processing pipeline. Returns exit code."""
    frames_dir = output_dir / "frames"

    total = len(directions) * frames_per_direction
    generated = []
    count = 0

    for direction in directions:
        print(f"\n=== Direction {direction.value} ({len(directions)} total) ===")
        for frame_num in range(1, frames_per_direction + 1):
            count += 1
            out_path = frames_dir / frame_filename(direction, frame_num)

            if SKIP_EXISTING and out_path.exists():
                print(f"  [{count}/{total}] {out_path.name} (cached)")
                img = PILImage.open(out_path)
                generated.append((frame_filename(direction, frame_num), img))
                continue

            spec = FrameSpec(direction, frame_num, frames_per_direction)
            prompt = build_prompt(character, spec)
            print(f"  [{count}/{total}] Generating {direction.value}_{frame_num:02d}...")

            result = adapter.generate(prompt, size=target_size)
            if not result.ok:
                print(f"  ERROR: {result.error}", file=sys.stderr)
                continue

            try:
                processed = process_single_frame(
                    result.image_bytes,
                    target_size=target_size,
                )
                save_frame(processed, frames_dir, direction, frame_num)
                generated.append((frame_filename(direction, frame_num), processed))
                print(f"  [{count}/{total}] {direction.value}_{frame_num:02d} saved ✓")
            except Exception as e:
                print(f"  ERROR processing frame: {e}", file=sys.stderr)
                import traceback
                traceback.print_exc()
                continue

    if not generated:
        print("ERROR: No frames were generated.", file=sys.stderr)
        return 1

    # Phase 2: Assemble sprite sheet
    if output_format in (OutputFormat.SHEET, OutputFormat.BOTH):
        print("\n=== Assembling sprite sheet ===")
        direction_codes = [d.value for d in directions]
        sheet = assemble_sprite_sheet(
            generated,
            direction_codes,
            frames_per_direction,
            target_size,
        )
        save_sprite_sheet(sheet, output_dir)
        print(f"  sprite_sheet.png saved ✓")

    # Phase 3: Create preview GIF
    if output_format in (OutputFormat.BOTH, OutputFormat.FRAMES):
        print("\n=== Creating preview GIF ===")
        first_dir = directions[0]
        preview_frames = [
            img for label, img in generated
            if label.startswith(f"{first_dir.value}_")
        ]
        if preview_frames:
            gif_path = output_dir / "preview.gif"
            create_preview_gif(preview_frames, str(gif_path), duration_ms=120)
            print(f"  preview.gif saved ✓")

    return 0


def main():
    parser = argparse.ArgumentParser(description="Generate RPG sprite frames via AI")
    parser.add_argument("--api", required=True, choices=["openai", "jimeng"])
    parser.add_argument("--character", required=True,
                        help="Character description (English)")
    parser.add_argument("--character-cn", required=True,
                        help="Character description (Chinese)")
    parser.add_argument("--directions", default="ALL4",
                        help="Comma-separated direction codes or ALL4/ALL8")
    parser.add_argument("--frames", type=int, default=8)
    parser.add_argument("--size", type=int, default=48)
    parser.add_argument("--output-format", default="both",
                        choices=["frames", "sheet", "both"])
    parser.add_argument("--output-dir", default="./sprites")

    args = parser.parse_args()

    # Validate API
    adapter_cls, build_prompt = ADAPTERS[args.api]
    adapter = adapter_cls()
    if not adapter.health_check():
        print(
            f"ERROR: {args.api} API key is invalid or service unreachable.",
            file=sys.stderr,
        )
        print(
            "Configure key via Python: "
            "from sprite_gen.utils.config import set_api_key; "
            f"set_api_key('{args.api}', 'YOUR_KEY')",
            file=sys.stderr,
        )
        return 1

    # Build config
    character = CharacterSpec(
        description_cn=args.character_cn,
        description_en=args.character,
        size_px=args.size,
    )
    directions = parse_directions(args.directions)
    if not directions:
        print("ERROR: No valid directions specified.", file=sys.stderr)
        return 1

    output_format = OutputFormat(args.output_format)

    # Create output directory
    out_dir = create_output_dir(args.output_dir, args.character)

    # Save manifest
    save_manifest(
        out_dir,
        character_description=args.character_cn,
        api=args.api,
        directions=[d.value for d in directions],
        frames_per_direction=args.frames,
        frame_size=args.size,
        output_format=args.output_format,
    )

    print(f"Output directory: {out_dir}")
    print(f"Character: {args.character_cn}")
    print(f"API: {args.api}")
    print(f"Directions: {len(directions)} ({', '.join(d.value for d in directions)})")
    print(f"Frames per direction: {args.frames}")
    print(f"Total frames to generate: {len(directions) * args.frames}")
    print(f"Frame size: {args.size}x{args.size}")
    print(f"Output format: {args.output_format}")
    print("-" * 50)

    exit_code = run_generation(
        adapter, build_prompt, character, directions,
        args.frames, args.size, out_dir, output_format,
    )

    if exit_code == 0:
        print(f"\nDone! Output: {out_dir}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
