"""
Prompts for Lore Spine field generation.
"""

from prompts.system_prompts import LORE_SPINE_SYSTEM_PROMPT
from services.context_builder import ContextBuilder


def get_lore_spine_system_prompt() -> str:
    """Get the system prompt for lore spine generation."""
    return LORE_SPINE_SYSTEM_PROMPT


def build_convergence_prompt(context: dict) -> str:
    """Build prompt for the Convergence field."""
    parts = []

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate these elements: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **The Convergence**

Describe the moment when all worlds were pulled together. Include:
- What witnesses experienced (sights, sounds, sensations)
- The immediate aftermath
- How different peoples interpreted what happened
- Any lasting physical or magical effects

Make it dramatic and evocative. This is the central mystery of the campaign.

## Output
Provide 2-3 paragraphs of vivid prose. Do not include the field label.""")

    return "\n".join(parts)


def build_time_since_prompt(context: dict) -> str:
    """Build prompt for the Time Since field."""
    parts = []

    if context.get("completed", {}).get("convergence"):
        parts.append(f"## Previous Content\n**The Convergence**: {context['completed']['convergence'][:500]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Time Since the Convergence**

Define:
- How long ago the Convergence occurred (years, generations, ages)
- Whether all Bubbles agree on the timeframe
- Any time anomalies or discrepancies
- How this affects culture and memory

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_purpose_theories_prompt(context: dict) -> str:
    """Build prompt for the Purpose Theories field."""
    parts = []

    completed = context.get("completed", {})
    if completed:
        parts.append("## Previous Content")
        for name, content in list(completed.items())[:2]:
            parts.append(f"**{name}**: {content[:300]}...")
        parts.append("")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **The Purpose (Theories)**

Create 4-5 competing theories about why the Convergence happened:
- Each theory should be believed by different factions
- Include both mundane and supernatural explanations
- Some should contradict each other
- At least one should hint at a darker purpose

Format as a numbered list with the theory name and a 1-2 sentence description.

## Output
Provide the theories as a formatted list. Do not include the field label.""")

    return "\n".join(parts)


def build_the_between_prompt(context: dict) -> str:
    """Build prompt for The Between field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("convergence"):
        parts.append(f"## The Convergence\n{completed['convergence'][:400]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **The Between**

Describe the void between Bubbles:
- What it looks like (or doesn't look like)
- What happens to those who enter it
- What creatures or entities dwell there
- How it affects those who travel through it
- Any resources or dangers it contains

Make it mysterious and threatening.

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_door_nature_prompt(context: dict) -> str:
    """Build prompt for Door Nature field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("the_between"):
        parts.append(f"## The Between\n{completed['the_between'][:400]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Door Nature**

Explain how Doors work in this setting:
- Did they always exist or did they form after the Convergence?
- What do they look like? (Always double doors, ornate, filled with runes that hint at what lies beyond)
- How does one use a Door? (They are permanent - once opened they cannot be closed)
- Are there restrictions on who can use them?
- Each side of a Door is made from materials of the OTHER world - how do people read these material clues?
- Can new Doors be created or old ones destroyed?

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_pantheon_status_prompt(context: dict) -> str:
    """Build prompt for Pantheon Status field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("convergence"):
        parts.append(f"## The Convergence\n{completed['convergence'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Pantheon Status**

Describe what happened to the gods:
- Did the gods come with their Bubbles or were they left behind?
- Are they cut off from their followers? Changed? Weakened?
- Did new gods emerge from the Convergence?
- How do different Bubbles' pantheons interact?
- Is there conflict between divine beings?
- What does this mean for clerics and divine magic?

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_universal_ancestries_prompt(context: dict) -> str:
    """Build prompt for Universal Ancestries field."""
    parts = []

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Universal Ancestries**

Define which ancestries appear across multiple Bubbles.
Use Draw Steel ancestries: Human, Dwarf, Elf, Orc, Hakaan, Polder, Memonek, Revenant, etc.

For each universal ancestry:
- Note that they exist in multiple Bubbles
- Describe any variations between Bubble versions
- Explain theories about why they're universal

Also note which ancestries are unique to specific Mother Worlds.

## Output
Provide a structured list of ancestries. Do not include the field label.""")

    return "\n".join(parts)


def build_magic_traditions_prompt(context: dict) -> str:
    """Build prompt for Magic Traditions field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("pantheon_status"):
        parts.append(f"## Pantheon Status\n{completed['pantheon_status'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Magic Traditions**

Describe how magic works post-Convergence:
- Has magic changed since the Convergence?
- Are there new limitations or possibilities?
- How do different Bubbles' magical traditions interact?
- Is there "wild magic" from the Convergence?
- What happens when magic from different Mother Worlds meets?

Reference Draw Steel's magic system where appropriate.

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_mother_worlds_prompt(context: dict) -> str:
    """Build prompt for Mother Worlds field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("universal_ancestries"):
        parts.append(f"## Universal Ancestries\n{completed['universal_ancestries'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Mother Worlds**

Define 3-5 distinct Mother Worlds that Bubbles can originate from:

For each Mother World:
- A evocative name
- A dominant theme/aesthetic (e.g., "gothic horror", "high fantasy", "prehistoric")
- Primary ancestries that came from there
- Distinctive magic or technology
- Cultural markers (naming conventions, architecture, values)

These will be used when creating Bubbles to give them origin and identity.

## Output
Provide a structured list of Mother Worlds. Do not include the field label.""")

    return "\n".join(parts)


def build_themes_prompt(context: dict) -> str:
    """Build prompt for Themes field."""
    parts = []

    completed = context.get("completed", {})
    # Summarize key elements for thematic coherence
    if completed:
        parts.append("## Campaign Elements So Far")
        for name, content in list(completed.items())[:4]:
            parts.append(f"**{name}**: {content[:200]}...")
        parts.append("")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Themes & Tone**

Based on the lore established above, define:
- 3-4 overarching themes for this campaign
- The emotional tone (dark, hopeful, mysterious, etc.)
- Key conflicts that resonate throughout
- Guidance for maintaining consistency in generated content

These themes will influence all subsequent generation.

## Output
Provide structured thematic guidance. Do not include the field label.""")

    return "\n".join(parts)


# Mapping of field names to prompt builders
LORE_SPINE_PROMPT_BUILDERS: dict[str, callable] = {
    "convergence": build_convergence_prompt,
    "time_since": build_time_since_prompt,
    "purpose_theories": build_purpose_theories_prompt,
    "the_between": build_the_between_prompt,
    "door_nature": build_door_nature_prompt,
    "pantheon_status": build_pantheon_status_prompt,
    "universal_ancestries": build_universal_ancestries_prompt,
    "magic_traditions": build_magic_traditions_prompt,
    "mother_worlds": build_mother_worlds_prompt,
    "themes": build_themes_prompt,
}


def get_lore_spine_prompt(field_name: str, context: dict) -> str:
    """Get the prompt for a lore spine field."""
    builder = LORE_SPINE_PROMPT_BUILDERS.get(field_name)
    if builder:
        return builder(context)

    # Fallback for unknown fields
    return f"""## Your Task
Generate content for: **{field_name}**

Provide detailed, evocative content for this lore spine field.

## Output
Do not include the field label."""
