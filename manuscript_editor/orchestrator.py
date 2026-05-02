"""Main pipeline orchestrator — coordinates all agents end-to-end."""

import asyncio
import time
import pathlib

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from .agents.analysis_agents import (
    StorylineAnalyst,
    CharacterAnalyst,
    CadenceAnalyst,
    DialogueAnalyst,
    SettingAnalyst,
    MarketAnalyst,
)
from .agents.editing_agents import DevelopmentalEditor, LineEditor, CopyEditor
from .report.report_generator import ReportGenerator
from .utils.document_parser import load_manuscript
from .utils.document_writer import save_text, save_report

console = Console()


class ManuscriptEditorPipeline:
    """Full end-to-end automated manuscript editing pipeline."""

    def __init__(self, output_dir: str | pathlib.Path | None = None):
        self.output_dir = pathlib.Path(output_dir) if output_dir else None

    async def run(self, manuscript_path: str | pathlib.Path) -> dict[str, pathlib.Path]:
        """Run the complete pipeline and return a dict of output file paths."""
        total_start = time.monotonic()

        console.print(Panel.fit(
            "[bold cyan]Automated Manuscript Editor[/bold cyan]\n"
            "[dim]Multi-agent AI editorial pipeline[/dim]",
            border_style="cyan",
        ))

        # ── Load manuscript ──────────────────────────────────────────────────
        console.print("\n[bold]Step 0 of 5:[/bold] Loading manuscript…")
        manuscript_text = load_manuscript(manuscript_path)
        word_count = len(manuscript_text.split())
        console.print(
            f"  [green]✓[/green] Loaded [bold]{word_count:,}[/bold] words "
            f"from [cyan]{manuscript_path}[/cyan]"
        )

        # ── Phase 1: Parallel analysis (6 agents simultaneously) ─────────────
        console.print("\n[bold]Step 1 of 5:[/bold] Running 6 specialist analyses in parallel…")
        analyses = await self._run_parallel_analysis(manuscript_text)
        console.print("  [green]✓[/green] All 6 analyses complete.")

        # Save individual analyses
        output_paths: dict[str, pathlib.Path] = {}
        for key, text in analyses.items():
            p = save_text(text, f"analysis_{key}.txt", self.output_dir)
            output_paths[f"analysis_{key}"] = p
            console.print(f"    [dim]Saved {p.name}[/dim]")

        # ── Phase 2: Editorial synthesis ─────────────────────────────────────
        console.print("\n[bold]Step 2 of 5:[/bold] Synthesizing analyses into master editorial brief…")
        rg = ReportGenerator()
        synthesis = await rg.synthesize(analyses)
        p = save_text(synthesis, "master_editorial_brief.txt", self.output_dir)
        output_paths["synthesis"] = p
        console.print(f"  [green]✓[/green] Brief saved → [cyan]{p.name}[/cyan]")

        # ── Phase 3: Sequential editing passes ───────────────────────────────
        console.print("\n[bold]Step 3 of 5:[/bold] Running 3 sequential editing passes…")

        console.print("  [yellow]→[/yellow] Developmental edit (restructuring & deepening)…")
        dev_editor = DevelopmentalEditor()
        developmental_edit = await dev_editor.edit(manuscript_text, analyses)
        p = save_text(developmental_edit, "edit_01_developmental.txt", self.output_dir)
        output_paths["developmental_edit"] = p
        console.print(f"  [green]✓[/green] Developmental edit saved → [cyan]{p.name}[/cyan]")

        console.print("  [yellow]→[/yellow] Line edit (prose elevation & sentence rhythm)…")
        line_editor = LineEditor()
        line_edit = await line_editor.edit(developmental_edit)
        p = save_text(line_edit, "edit_02_line.txt", self.output_dir)
        output_paths["line_edit"] = p
        console.print(f"  [green]✓[/green] Line edit saved → [cyan]{p.name}[/cyan]")

        console.print("  [yellow]→[/yellow] Copy edit (grammar, punctuation, consistency)…")
        copy_editor = CopyEditor()
        copy_edit = await copy_editor.edit(line_edit)
        p = save_text(copy_edit, "edit_03_copy_final.txt", self.output_dir)
        output_paths["copy_edit"] = p
        console.print(f"  [green]✓[/green] Copy edit saved → [cyan]{p.name}[/cyan]")

        # ── Phase 4: Final editorial report ──────────────────────────────────
        console.print("\n[bold]Step 4 of 5:[/bold] Generating comprehensive editorial report…")
        report = await rg.generate_report(
            analyses, synthesis, developmental_edit, line_edit, copy_edit
        )
        p = save_report(report, self.output_dir)
        output_paths["report"] = p
        console.print(f"  [green]✓[/green] Editorial report saved → [cyan]{p.name}[/cyan]")

        # ── Done ──────────────────────────────────────────────────────────────
        elapsed = time.monotonic() - total_start
        console.print(f"\n[bold]Step 5 of 5:[/bold] Pipeline complete.")
        console.print(
            Panel(
                f"[bold green]All done![/bold green]  "
                f"Total time: [bold]{elapsed:.0f}s[/bold]\n\n"
                + "\n".join(
                    f"  [cyan]{k}[/cyan] → {v}" for k, v in output_paths.items()
                ),
                title="Output Files",
                border_style="green",
            )
        )
        return output_paths

    async def _run_parallel_analysis(
        self, manuscript_text: str
    ) -> dict[str, str]:
        """Run all 6 analysis agents concurrently and return their results."""
        agents = {
            "storyline": StorylineAnalyst(),
            "character": CharacterAnalyst(),
            "cadence": CadenceAnalyst(),
            "dialogue": DialogueAnalyst(),
            "setting": SettingAnalyst(),
            "market": MarketAnalyst(),
        }

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            tasks = {
                key: progress.add_task(f"  [{key}] analysing…", total=None)
                for key in agents
            }

            async def _run_one(key: str) -> tuple[str, str]:
                result = await agents[key].analyze(manuscript_text)
                progress.update(tasks[key], description=f"  [green]✓[/green] [{key}] done")
                return key, result

            results = await asyncio.gather(*[_run_one(k) for k in agents])

        return dict(results)
