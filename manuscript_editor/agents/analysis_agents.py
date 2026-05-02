"""Six parallel analysis agents — each examines the manuscript through a specialist lens."""

from .base_agent import BaseAgent
from ..config import SYSTEM_PROMPTS


_STORYLINE_INSTRUCTIONS = """
Perform a comprehensive storyline and narrative structure analysis of this manuscript.

Assess and report on:
1. **Story Architecture** — Does it follow a coherent three-act or equivalent structure? Where are the key turning points, midpoint, climax, and resolution?
2. **Opening Hook** — Does the first page compel the reader to continue? What is working or not working?
3. **Narrative Drive** — Is the central dramatic question clear? Does tension escalate across chapters?
4. **Pacing** — Are there saggy middles, rushed climaxes, or dragging openings? Cite exact passages.
5. **Cause-and-Effect Logic** — Do plot events flow naturally from character decisions and established story logic?
6. **Thematic Coherence** — Is the central theme woven through the narrative, or is it stated but not demonstrated?
7. **Stakes and Consequences** — Are the stakes clear and escalating? Do character choices have meaningful consequences?
8. **Scene-Level Function** — Does every scene advance plot, reveal character, or do both? Flag any that do neither.
9. **Ending** — Is the resolution earned and satisfying? Are key promises set up in act one paid off?

Cite specific line numbers or passages for every significant observation. Provide a prioritized list of the top 5 structural improvements.
"""

_CHARACTER_INSTRUCTIONS = """
Perform a deep character analysis of this manuscript.

Assess and report on:
1. **Protagonist Arc** — What is the protagonist's internal wound, desire, and need? Does their arc resolve convincingly?
2. **Character Voice Differentiation** — Do different characters sound distinct, or are they interchangeable?
3. **Motivation Clarity** — Are character motivations clear and consistent throughout? Flag any unmotivated behavior.
4. **Secondary Characters** — Are supporting characters three-dimensional with their own goals, or are they plot devices?
5. **Antagonist Complexity** — Does the antagonist have understandable motivations, or are they a generic villain?
6. **Character-Driven Choices** — Do characters drive the plot through active choices, or are they passive and reactive?
7. **Emotional Authenticity** — Do characters respond to events in psychologically believable ways?
8. **Relationship Dynamics** — Are key relationships developed with sufficient depth and nuance?
9. **Character Introduction** — Are characters introduced memorably and efficiently?
10. **Unearned Transformations** — Flag any moments where a character changes without sufficient on-page justification.

Cite specific passages. Provide a prioritized list of the top 5 character development improvements.
"""

_CADENCE_INSTRUCTIONS = """
Perform a comprehensive prose rhythm and pacing analysis of this manuscript.

Assess and report on:
1. **Sentence Length Variation** — Is there a healthy mix of short punchy sentences and longer flowing ones? Flag monotonous stretches.
2. **Paragraph Rhythm** — Do paragraph lengths vary to control reader pace? Are white-space breaks used effectively?
3. **Scene Momentum** — Does each scene open with enough energy and close with a hook that propels the reader forward?
4. **Chapter Pacing** — Does momentum build across chapters? Are any chapters too slow or too rushed?
5. **Action vs. Reflection Balance** — Is there a good balance between high-action beats and quieter reflective moments?
6. **Verbosity vs. Compression** — Identify passages that are overwritten (too many words, redundant adjectives) or underwritten (too sparse for the emotional moment).
7. **Prose Density** — Are description-heavy sections balanced with dialogue and action?
8. **Opening and Closing Lines** — Evaluate the first and last line of each chapter for their hook/cliffhanger potential.
9. **Word-Level Rhythm** — Identify overused words, filler phrases, and passive constructions that slow the prose.
10. **Tension Micro-Management** — Are tense moments delivered with appropriately clipped, urgent prose?

Cite line numbers for every example. Provide a prioritized list of the top 5 prose rhythm improvements.
"""

_DIALOGUE_INSTRUCTIONS = """
Perform a comprehensive dialogue and voice analysis of this manuscript.

Assess and report on:
1. **Authenticity** — Does dialogue sound like natural human speech? Flag stilted, formal, or on-the-nose exchanges.
2. **Subtext** — Do characters say what they mean, or is there productive tension between what they say and feel? Flag flat, literal exchanges.
3. **Voice Differentiation** — Can you tell which character is speaking without dialogue tags? Or do all characters sound identical?
4. **Dialogue Tags** — Are tags varied and well-chosen? Flag overuse of adverbial beats ("she said coldly"), misuse of non-said tags ("retorted", "exclaimed mid-sentence"), or excessive attribution.
5. **Expository Dialogue** — Flag any "as you know, Bob" speeches where characters tell each other things they already know — purely for the reader's benefit.
6. **Dialogue Function** — Does every exchange advance plot, reveal character, or both? Flag exchanges that do neither.
7. **Interruption and Overlap** — Is there natural interruption, trailing off, and overlapping talk that reflects real conversation?
8. **Silence and Beats** — Are action beats and pauses used effectively within dialogue scenes?
9. **Internal Monologue** — Is the character's inner voice distinctive and used at appropriate moments without over-explaining?
10. **Period/Register Consistency** — Does the dialogue fit the setting's time period and social register?

Cite exact line numbers for every flagged exchange. Suggest specific rewrites for the 3 worst examples. Provide a prioritized list of the top 5 dialogue improvements.
"""

_SETTING_INSTRUCTIONS = """
Perform a comprehensive setting, world-building, and atmosphere analysis of this manuscript.

Assess and report on:
1. **Sensory Grounding** — Does the prose engage all five senses, or rely primarily on visual description? Cite thin passages.
2. **Setting as Character** — Does the setting reflect or contrast with the characters' emotional states? Does it function as more than backdrop?
3. **World-Building Density** — Is world-building woven naturally into the narrative, or dumped in expository blocks? Flag info-dumps.
4. **Internal Consistency** — Are the rules of the world (magic systems, social structures, geography) consistent throughout? Flag contradictions.
5. **Atmospheric Coherence** — Does the tone and atmosphere of settings match the emotional beats of scenes?
6. **Missed Sensory Opportunities** — Identify key scenes where richer environmental detail would heighten tension, theme, or character.
7. **Unique World Details** — Does the world feel distinctively realized, or could it be any generic fantasy/contemporary/sci-fi setting?
8. **Transition and Orientation** — Are scene transitions clear? Do readers always know where they are and when?
9. **Physical Grounding in Scenes** — Are characters physically grounded in space during scenes, or do they float in a white room?
10. **Setting and Theme Alignment** — Does the physical world reinforce the manuscript's central themes?

Cite specific passages. Provide a prioritized list of the top 5 world-building and setting improvements.
"""

_MARKET_INSTRUCTIONS = """
Perform a comprehensive commercial viability and market positioning analysis of this manuscript.

Assess and report on:
1. **Genre Identification** — What genre(s) and subgenre(s) does this fit? Is the genre execution clean or muddied?
2. **Target Audience** — Who is the core reader? Age range, reading preferences, comparable reader profile.
3. **Commercial Hooks** — What are the manuscript's strongest commercial selling points (concept, character, world, voice)?
4. **Market Differentiation** — How does this stand out from existing titles in the genre? What is its unique angle?
5. **Comparable Titles (Comps)** — Name 3-5 specific published books this would sit next to, with a brief explanation.
6. **Series Potential** — Does this have series/franchise potential, or is it a standalone?
7. **Query Letter Pitch** — Write a 2-sentence pitch suitable for a literary agent query letter.
8. **Traditional vs. Self-Publishing Path** — Which route makes more sense for this manuscript, and why?
9. **Market Timing** — Is the setting, theme, or premise aligned with current publishing trends or reader appetite?
10. **Weaknesses that Would Hurt Sales** — What specific elements, if not fixed, would prevent this from selling in the current market?

Be specific and honest. Name real comp titles. Identify the manuscript's genuine commercial strengths and weaknesses.
"""


class StorylineAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["storyline"], manuscript_text, _STORYLINE_INSTRUCTIONS
        )


class CharacterAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["character"], manuscript_text, _CHARACTER_INSTRUCTIONS
        )


class CadenceAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["cadence"], manuscript_text, _CADENCE_INSTRUCTIONS
        )


class DialogueAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["dialogue"], manuscript_text, _DIALOGUE_INSTRUCTIONS
        )


class SettingAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["setting"], manuscript_text, _SETTING_INSTRUCTIONS
        )


class MarketAnalyst(BaseAgent):
    async def analyze(self, manuscript_text: str) -> str:
        return await self.call_analysis(
            SYSTEM_PROMPTS["market"], manuscript_text, _MARKET_INSTRUCTIONS
        )
