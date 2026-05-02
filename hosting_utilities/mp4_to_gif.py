"""CLI utility to convert an MP4 file into a GIF using ffmpeg."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from typing import Sequence


def positive_int(value: str) -> int:
    """Return a strictly positive integer."""
    parsed = int(value)
    if parsed <= 0:
        msg = "Value must be a positive integer."
        raise argparse.ArgumentTypeError(msg)
    return parsed


def positive_float(value: str) -> float:
    """Return a strictly positive float."""
    parsed = float(value)
    if parsed <= 0:
        msg = "Value must be a positive number."
        raise argparse.ArgumentTypeError(msg)
    return parsed


def non_negative_float(value: str) -> float:
    """Return a non-negative float."""
    parsed = float(value)
    if parsed < 0:
        msg = "Value must be a non-negative number."
        raise argparse.ArgumentTypeError(msg)
    return parsed


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line arguments for mp4->gif conversion."""
    parser = argparse.ArgumentParser(
        prog="mp4_to_gif",
        description="Convert an MP4 file to GIF using ffmpeg.",
    )
    parser.add_argument(
        "input",
        metavar="INPUT_MP4",
        help="Path to the source MP4 file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="OUTPUT_GIF",
        help="Output GIF path. Defaults to the input filename with .gif extension.",
    )
    parser.add_argument(
        "--fps",
        type=positive_int,
        default=12,
        help="GIF frame rate. Lower values reduce GIF size (default: 12).",
    )
    parser.add_argument(
        "--width",
        type=positive_int,
        default=480,
        help="Output width in pixels. Height is auto-scaled (default: 480).",
    )
    parser.add_argument(
        "--start",
        type=non_negative_float,
        default=None,
        help="Start time in seconds (optional).",
    )
    parser.add_argument(
        "--duration",
        type=positive_float,
        default=None,
        help="Duration in seconds (optional).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite output file if it already exists.",
    )
    return parser.parse_args(argv)


def resolve_output_path(input_path: Path, output_path: str | None) -> Path:
    """Resolve the output path from CLI args."""
    if output_path:
        return Path(output_path).expanduser()
    return input_path.with_suffix(".gif")


def build_ffmpeg_command(
    ffmpeg_binary: str,
    input_path: Path,
    output_path: Path,
    fps: int,
    width: int,
    start: float | None,
    duration: float | None,
    overwrite: bool,
) -> list[str]:
    """Build an ffmpeg command for high-quality GIF output."""
    filter_chain = (
        f"fps={fps},scale={width}:-1:flags=lanczos,"
        "split[s0][s1];"
        "[s0]palettegen=max_colors=256[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=5"
    )

    command = [ffmpeg_binary, "-hide_banner", "-loglevel", "error", "-y" if overwrite else "-n"]
    if start is not None:
        command.extend(["-ss", str(start)])
    if duration is not None:
        command.extend(["-t", str(duration)])
    command.extend(
        [
            "-i",
            str(input_path),
            "-filter_complex",
            filter_chain,
            "-loop",
            "0",
            str(output_path),
        ]
    )

    return command


def convert_mp4_to_gif(args: argparse.Namespace) -> Path:
    """Convert an MP4 file to GIF and return the output path."""
    input_path = Path(args.input).expanduser()
    if not input_path.exists():
        msg = f"Input file does not exist: {input_path}"
        raise FileNotFoundError(msg)
    if not input_path.is_file():
        msg = f"Input path is not a file: {input_path}"
        raise ValueError(msg)
    if input_path.suffix.lower() != ".mp4":
        msg = f"Input file must be an .mp4 file: {input_path}"
        raise ValueError(msg)

    ffmpeg_binary = shutil.which("ffmpeg")
    if ffmpeg_binary is None:
        msg = "ffmpeg is not installed or not available in PATH."
        raise RuntimeError(msg)

    output_path = resolve_output_path(input_path, args.output)
    if output_path.suffix.lower() != ".gif":
        msg = f"Output file must use a .gif extension: {output_path}"
        raise ValueError(msg)
    if output_path.exists() and not args.overwrite:
        msg = f"Output file already exists. Use --overwrite to replace it: {output_path}"
        raise FileExistsError(msg)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = build_ffmpeg_command(
        ffmpeg_binary=ffmpeg_binary,
        input_path=input_path,
        output_path=output_path,
        fps=args.fps,
        width=args.width,
        start=args.start,
        duration=args.duration,
        overwrite=args.overwrite,
    )

    completed_process = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed_process.returncode != 0:
        error_text = completed_process.stderr.strip() or completed_process.stdout.strip()
        msg = f"ffmpeg conversion failed. {error_text}"
        raise RuntimeError(msg)

    return output_path


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint."""
    args = parse_args(argv)
    try:
        output_path = convert_mp4_to_gif(args)
    except (FileNotFoundError, ValueError, RuntimeError) as error:
        print(f"Error: {error}")
        return 1

    print(f"GIF written to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
