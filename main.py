#!/usr/bin/env python3
"""
Automated Manuscript Editor
Usage: python main.py <manuscript_file> [--output-dir <dir>]
"""

import argparse
import asyncio
import sys

from rich.console import Console

console = Console()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="manuscript-editor",
        description=(
            "Fully automated multi-agent AI manuscript editor. "
            "Analyses storyline, character, pacing, dialogue, setting, and market "
            "viability, then produces three rounds of edited output and a "
            "comprehensive editorial report."
        ),
    )
    parser.add_argument(
        "manuscript",
        help="Path to the manuscript file (.txt, .md, or .docx)",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        metavar="DIR",
        help="Directory for all output files (default: outputs/)",
    )
    return parser.parse_args()


async def main() -> int:
    args = parse_args()

    try:
        # Import here so any import errors are reported cleanly
        from manuscript_editor.orchestrator import ManuscriptEditorPipeline
    except ImportError as exc:
        console.print(f"[red]Import error:[/red] {exc}")
        console.print(
            "Make sure dependencies are installed: "
            "[bold]pip install -r requirements.txt[/bold]"
        )
        return 1

    import os
    if not os.environ.get("ANTHROPIC_API_KEY"):
        console.print(
            "[red]Error:[/red] ANTHROPIC_API_KEY environment variable is not set."
        )
        return 1

    pipeline = ManuscriptEditorPipeline(output_dir=args.output_dir)
    try:
        await pipeline.run(args.manuscript)
    except FileNotFoundError as exc:
        console.print(f"[red]File not found:[/red] {exc}")
        return 1
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user.[/yellow]")
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
