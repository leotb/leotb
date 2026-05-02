"""Three sequential editing agents — each rewrites the manuscript at a deeper level."""

from .base_agent import BaseAgent
from ..config import SYSTEM_PROMPTS


_DEVELOPMENTAL_INSTRUCTIONS = """
You are performing a full developmental edit of this manuscript. You have received the following specialist analyses:

{analyses}

---

Using these analyses as your guide, rewrite the entire manuscript with the following developmental edits applied:

1. **Restructure** any scenes or chapters that disrupt narrative momentum. Move, combine, or cut scenes as needed.
2. **Strengthen the opening** — rewrite the first scene to open with a stronger hook that plunges the reader into the story's world and conflict immediately.
3. **Deepen the protagonist** — add interiority, sharpen their desire and wound, ensure their arc is clear and earned by the end.
4. **Elevate the antagonist** — give the opposition genuine complexity and coherent motivation.
5. **Sharpen stakes** — make sure the reader understands clearly what the protagonist stands to lose and why it matters.
6. **Fix cause-and-effect gaps** — ensure every major plot development arises from character choices and established story logic.
7. **Strengthen the climax** — ensure it is earned, not rushed, and resolves both the external conflict and the protagonist's internal arc.
8. **Weave theme** — ensure the central theme is dramatized through action and consequence, not just stated.
9. **Pace judiciously** — trim slow passages, expand rushed ones.

Preserve the author's voice. Output the COMPLETE rewritten manuscript — every chapter, every scene. Do not summarize or skip sections. Label each chapter clearly.
"""

_LINE_INSTRUCTIONS = """
You are performing a full line edit of this manuscript. A developmental edit has already been applied.

Your job is to elevate every sentence:

1. **Cut ruthlessly** — remove every word that does not earn its place. Tighten wordy constructions.
2. **Strengthen verbs** — replace weak verb + adverb combinations with precise, active verbs. Eliminate "was/were" where a stronger construction exists.
3. **Vary sentence structure** — break up monotonous runs of similarly structured sentences. Mix short and long for rhythm.
4. **Fix passive voice** — rewrite passive constructions as active where it serves clarity and pace.
5. **Sharpen dialogue** — cut on-the-nose exchanges, add subtext, ensure each character has a distinctive voice. Replace said-bookisms ("retorted", "exclaimed", "stated", "questioned") with "said/asked" plus action beats.
6. **Ground scenes sensorially** — where description is thin, add two or three specific sensory details (sound, smell, texture) that illuminate character or mood.
7. **Elevate figurative language** — replace clichéd metaphors and similes with fresh, specific imagery.
8. **Remove filters** — cut filtering language ("she thought that", "he noticed that", "she felt that") in favour of direct experience.
9. **Fix head-hopping** — maintain consistent POV within scenes.
10. **First and last lines** — make sure every chapter opens with a strong hook and closes with a line that compels the reader forward.

Output the COMPLETE line-edited manuscript. Do not summarize or skip sections. Label each chapter clearly.
"""

_COPY_INSTRUCTIONS = """
You are performing a meticulous copy edit of this manuscript. Developmental and line editing are complete.

Your job is precision error correction while preserving intentional style:

1. **Grammar and syntax** — correct all grammatical errors, sentence fragments (unless intentional), run-on sentences, subject-verb agreement issues, and pronoun-antecedent disagreement.
2. **Punctuation** — fix comma splices, missing Oxford commas, incorrect em-dash/en-dash usage, quotation mark placement, and ellipsis formatting.
3. **Spelling** — correct all misspellings. Be alert to homophones (their/there/they're, its/it's, etc.).
4. **Dialogue punctuation** — ensure quotation marks, dialogue tags, and end punctuation follow standard publishing convention (US or UK — be consistent).
5. **Consistency** — flag and fix any inconsistencies in: character names, place names, timeline, physical descriptions of characters, and established world facts.
6. **Capitalization** — ensure consistent capitalization of proper nouns, invented terms, and titles.
7. **Tense consistency** — fix any unintentional tense shifts.
8. **Number formatting** — apply consistent rules for spelled-out numbers vs. numerals.
9. **Formatting** — ensure chapter headings, section breaks, and paragraph indentation are consistent throughout.
10. **Continuity** — flag any factual or continuity errors within the story (e.g., a character in two places at once, an object that disappears without explanation).

Output the COMPLETE copy-edited manuscript. Mark any remaining continuity issues you cannot resolve alone in [brackets] for the author's attention.
"""


class DevelopmentalEditor(BaseAgent):
    async def edit(self, manuscript_text: str, analyses: dict[str, str]) -> str:
        analysis_block = _format_analyses(analyses)
        instructions = _DEVELOPMENTAL_INSTRUCTIONS.format(analyses=analysis_block)
        return await self.call_editing_stream(
            SYSTEM_PROMPTS["developmental"], manuscript_text, instructions
        )


class LineEditor(BaseAgent):
    async def edit(self, manuscript_text: str) -> str:
        return await self.call_editing_stream(
            SYSTEM_PROMPTS["line"], manuscript_text, _LINE_INSTRUCTIONS
        )


class CopyEditor(BaseAgent):
    async def edit(self, manuscript_text: str) -> str:
        return await self.call_editing_stream(
            SYSTEM_PROMPTS["copy"], manuscript_text, _COPY_INSTRUCTIONS
        )


def _format_analyses(analyses: dict[str, str]) -> str:
    sections = []
    labels = {
        "storyline": "STORYLINE & NARRATIVE STRUCTURE",
        "character": "CHARACTER DEVELOPMENT",
        "cadence": "PROSE RHYTHM & PACING",
        "dialogue": "DIALOGUE & VOICE",
        "setting": "SETTING & WORLD-BUILDING",
        "market": "MARKET POSITIONING",
    }
    for key, label in labels.items():
        if key in analyses:
            sections.append(f"## {label}\n\n{analyses[key]}")
    return "\n\n---\n\n".join(sections)
