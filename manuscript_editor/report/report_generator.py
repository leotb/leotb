"""Synthesize all specialist analyses into a comprehensive editorial report."""

from ..agents.base_agent import BaseAgent
from ..config import SYSTEM_PROMPTS, REPORT_MAX_TOKENS, SYNTHESIS_MAX_TOKENS


_SYNTHESIS_INSTRUCTIONS = """
You have received six specialist analyses of the same manuscript:
- Storyline & Narrative Structure
- Character Development
- Prose Rhythm & Pacing
- Dialogue & Voice
- Setting & World-Building
- Market Positioning

Below are all six analyses:

{analyses}

---

Your task: Synthesize these six analyses into a single, unified "Master Editorial Brief" for the editing team.

The brief must:
1. **Identify the 3 most urgent structural/craft issues** that must be addressed before anything else — the ones that, if left unfixed, would prevent the manuscript from succeeding.
2. **Identify the 3 strongest assets** — what is genuinely working and must be preserved through all editing passes.
3. **Create a prioritized action list** ranked by impact, grouping related issues from different analyses that share a root cause.
4. **Flag any contradictions** between specialist analyses (e.g., the dialogue analyst loves the protagonist's voice while the character analyst says it's inconsistent — note this tension and recommend a resolution).
5. **Estimate the editorial scope** — is this a light polish, a moderate revision, or a deep structural overhaul? Be honest.

Write clearly and concisely. This brief will be handed directly to the developmental editor.
"""

_REPORT_INSTRUCTIONS = """
You are compiling the final comprehensive editorial report for the author.

You have:
1. Six specialist analyses (storyline, character, cadence, dialogue, setting, market)
2. A master editorial brief synthesizing all six
3. Three rounds of edited manuscript (developmental, line, and copy edits)

All of this material is below:

{all_content}

---

Write a complete **Editorial Report** for the author. The report must include:

## 1. Executive Summary (250–300 words)
A clear, honest overview of the manuscript's current state, its commercial potential, and the path to publication readiness.

## 2. Strengths (bulleted)
What is genuinely working — voice, concept, pacing, character, world — with specific citations from the manuscript.

## 3. Core Issues by Priority

### Priority 1 — Must Fix Before Submission
List the 3–5 issues that, if not addressed, would result in an agent or editor passing. Be specific; cite passages.

### Priority 2 — Significant Improvements
Issues that meaningfully improve the manuscript's quality. 5–8 items.

### Priority 3 — Polish Pass
Smaller issues to address in the final draft. As many as needed.

## 4. Chapter-by-Chapter Notes
Brief, specific notes on each chapter covering its strongest moment and its most important problem.

## 5. Dialogue Report
A focused section on the dialogue issues found, with specific rewrites for the 3 worst exchanges.

## 6. Market Analysis & Positioning
Comp titles, target audience, pitch paragraph, and path to market.

## 7. Editorial Roadmap
A numbered, sequenced action plan the author can follow to revise the manuscript. Be specific about what to do first, second, third.

## 8. Final Verdict
An honest assessment: is this manuscript ready to query? If not, what is the one most important thing the author must fix?

Use a warm but honest professional tone. Authors need truth, not just encouragement. Cite specific passages throughout.
"""


class ReportGenerator(BaseAgent):
    async def synthesize(self, analyses: dict[str, str]) -> str:
        """Produce the master editorial brief from the six specialist analyses."""
        formatted = _format_analyses(analyses)
        instructions = _SYNTHESIS_INSTRUCTIONS.format(analyses=formatted)
        return await self.call_synthesis(
            SYSTEM_PROMPTS["report"],
            instructions,
            max_tokens=SYNTHESIS_MAX_TOKENS,
        )

    async def generate_report(
        self,
        analyses: dict[str, str],
        synthesis: str,
        developmental_edit: str,
        line_edit: str,
        copy_edit: str,
    ) -> str:
        """Produce the final comprehensive editorial report for the author."""
        all_content = _assemble_report_content(
            analyses, synthesis, developmental_edit, line_edit, copy_edit
        )
        instructions = _REPORT_INSTRUCTIONS.format(all_content=all_content)
        return await self.call_synthesis(
            SYSTEM_PROMPTS["report"],
            instructions,
            max_tokens=REPORT_MAX_TOKENS,
        )


def _format_analyses(analyses: dict[str, str]) -> str:
    labels = {
        "storyline": "STORYLINE & NARRATIVE STRUCTURE",
        "character": "CHARACTER DEVELOPMENT",
        "cadence": "PROSE RHYTHM & PACING",
        "dialogue": "DIALOGUE & VOICE",
        "setting": "SETTING & WORLD-BUILDING",
        "market": "MARKET POSITIONING",
    }
    sections = []
    for key, label in labels.items():
        if key in analyses:
            sections.append(f"### {label}\n\n{analyses[key]}")
    return "\n\n---\n\n".join(sections)


def _assemble_report_content(
    analyses: dict[str, str],
    synthesis: str,
    developmental_edit: str,
    line_edit: str,
    copy_edit: str,
) -> str:
    parts = [
        "# SPECIALIST ANALYSES\n\n" + _format_analyses(analyses),
        "# MASTER EDITORIAL BRIEF\n\n" + synthesis,
        "# DEVELOPMENTAL EDIT (excerpt — first 3000 chars)\n\n"
        + developmental_edit[:3000] + "\n[... full text saved separately ...]",
        "# LINE EDIT (excerpt — first 3000 chars)\n\n"
        + line_edit[:3000] + "\n[... full text saved separately ...]",
        "# COPY EDIT (excerpt — first 3000 chars)\n\n"
        + copy_edit[:3000] + "\n[... full text saved separately ...]",
    ]
    return "\n\n" + "=" * 80 + "\n\n".join(parts)
