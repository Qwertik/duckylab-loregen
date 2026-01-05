"""
Prompts for NPC field generation.

Note: combat_stats and negotiation_stats are stubs awaiting Draw Steel samples.
"""

from prompts.system_prompts import NPC_SYSTEM_PROMPT


def get_npc_system_prompt() -> str:
    """Get the system prompt for NPC generation."""
    return NPC_SYSTEM_PROMPT


def build_concept_prompt(context: dict) -> str:
    """Build prompt for the NPC Concept field."""
    parts = []

    bubble = context.get("bubble", {})
    if bubble.get("bubble_name"):
        parts.append(f"## Bubble\n{bubble['bubble_name'][:100]}\n")
    if bubble.get("mother_world"):
        parts.append(f"## Mother World\n{bubble['mother_world'][:200]}...\n")

    poi = context.get("poi", {})
    if poi.get("poi_name"):
        parts.append(f"## Associated POI\n{poi['poi_name'][:100]}\n")
    if poi.get("poi_description"):
        parts.append(f"## POI Description\n{poi['poi_description'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **NPC Concept**

Create a high-concept summary of this NPC:
- Role in the world (occupation, social position)
- What makes them interesting or unique
- Their relationship to the setting
- A hook or quirk that makes them memorable

Think in terms of "The [adjective] [role] who [defining trait]"

## Output
Provide 1-2 sentences capturing the NPC essence. Do not include the field label.""")

    return "\n".join(parts)


def build_npc_name_prompt(context: dict) -> str:
    """Build prompt for the NPC Name field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## NPC Concept\n{completed['concept'][:200]}\n")

    bubble = context.get("bubble", {})
    if bubble.get("mother_world"):
        parts.append(f"## Mother World\n{bubble['mother_world'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("universal_ancestries"):
        parts.append(f"## Ancestries\n{lore_spine['universal_ancestries'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **NPC Name**

Create a fitting name for this character:
- Should match the naming conventions of their culture/ancestry
- Include any titles or epithets if appropriate
- Consider nicknames or aliases

## Output
Provide the full name and any variants. Do not include the field label.""")

    return "\n".join(parts)


def build_ancestry_background_prompt(context: dict) -> str:
    """Build prompt for the Ancestry & Background field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## Concept\n{completed['concept'][:200]}\n")
    if completed.get("npc_name"):
        parts.append(f"## Name\n{completed['npc_name'][:100]}\n")

    bubble = context.get("bubble", {})
    if bubble.get("mother_world"):
        parts.append(f"## Mother World\n{bubble['mother_world'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("universal_ancestries"):
        parts.append(f"## Ancestries\n{lore_spine['universal_ancestries'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Ancestry & Background**

Define this NPC's origins:
- Ancestry (use Draw Steel ancestries: Human, Dwarf, Elf, Orc, Hakaan, Polder, Memonek, Revenant, etc.)
- Where they grew up
- Social background (class, profession)
- How they came to be where they are now

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_appearance_prompt(context: dict) -> str:
    """Build prompt for the Appearance field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## Concept\n{completed['concept'][:150]}\n")
    if completed.get("ancestry_background"):
        parts.append(f"## Background\n{completed['ancestry_background'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Appearance**

Describe what players see when they meet this NPC:
- Physical features (height, build, coloring)
- Distinctive traits (scars, tattoos, mannerisms)
- Typical clothing and equipment
- First impression they give

## Output
Provide 1-2 paragraphs of visual description. Do not include the field label.""")

    return "\n".join(parts)


def build_personality_prompt(context: dict) -> str:
    """Build prompt for the Personality field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## Concept\n{completed['concept'][:150]}\n")
    if completed.get("ancestry_background"):
        parts.append(f"## Background\n{completed['ancestry_background'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Personality**

Define this NPC's character:
- Core personality traits (2-3 dominant traits)
- How they interact with others
- Verbal and physical mannerisms
- What they value and what they despise
- Quirks or habits

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_motivation_prompt(context: dict) -> str:
    """Build prompt for the Motivation field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["concept", "personality", "ancestry_background"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Motivation**

What drives this NPC:
- Primary goal (what they're actively pursuing)
- Underlying needs (what they really want)
- What they fear or avoid
- What would make them take risks

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_secret_prompt(context: dict) -> str:
    """Build prompt for the Secret field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["concept", "motivation", "ancestry_background"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Secret**

What is this NPC hiding:
- A secret that could change how others see them
- Something from their past
- A hidden agenda or secondary motivation
- Who knows about it and who must never know

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_relationships_prompt(context: dict) -> str:
    """Build prompt for the Relationships field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["concept", "motivation", "secret"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    poi = context.get("poi", {})
    if poi.get("faction_presence"):
        parts.append(f"## Nearby Factions\n{poi['faction_presence'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Relationships**

Who matters to this NPC:
- Key allies or friends
- Enemies or rivals
- Family connections
- Professional relationships
- Romantic interests

List 3-5 relationships with brief descriptions.

## Output
Provide a list of relationships. Do not include the field label.""")

    return "\n".join(parts)


def build_combat_stats_prompt(context: dict) -> str:
    """Build prompt for Combat Stats field (stub for Draw Steel)."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## Concept\n{completed['concept'][:200]}\n")
    if completed.get("ancestry_background"):
        parts.append(f"## Background\n{completed['ancestry_background'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Combat Stats**

NOTE: Full Draw Steel stat block generation will be implemented when samples are provided.

For now, provide a narrative combat description:
- Combat role (tank, striker, support, controller)
- Fighting style and preferred weapons
- Special abilities or tactics
- Threat level (minion, standard, elite, boss)

## Output
Provide combat narrative. Full stat blocks coming in future update.""")

    return "\n".join(parts)


def build_negotiation_stats_prompt(context: dict) -> str:
    """Build prompt for Negotiation Stats field (stub for Draw Steel)."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("concept"):
        parts.append(f"## Concept\n{completed['concept'][:200]}\n")
    if completed.get("personality"):
        parts.append(f"## Personality\n{completed['personality'][:200]}...\n")
    if completed.get("motivation"):
        parts.append(f"## Motivation\n{completed['motivation'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Negotiation Stats**

NOTE: Full Draw Steel negotiation stat block will be implemented when samples are provided.

For now, provide negotiation guidance:
- Preferred approaches (reason, charm, intimidation)
- What they want from negotiations
- Red lines they won't cross
- What would convince them

## Output
Provide negotiation narrative. Full stat blocks coming in future update.""")

    return "\n".join(parts)


# =============================================================================
# Prompt Builder Mapping
# =============================================================================

NPC_PROMPT_BUILDERS: dict[str, callable] = {
    "concept": build_concept_prompt,
    "npc_name": build_npc_name_prompt,
    "ancestry_background": build_ancestry_background_prompt,
    "appearance": build_appearance_prompt,
    "personality": build_personality_prompt,
    "motivation": build_motivation_prompt,
    "secret": build_secret_prompt,
    "relationships": build_relationships_prompt,
    "combat_stats": build_combat_stats_prompt,
    "negotiation_stats": build_negotiation_stats_prompt,
}


def get_npc_prompt(field_name: str, context: dict) -> str:
    """Get the prompt for an NPC field."""
    builder = NPC_PROMPT_BUILDERS.get(field_name)
    if builder:
        return builder(context)

    # Fallback
    return f"""## Your Task
Generate content for: **{field_name.replace('_', ' ').title()}**

Provide detailed content for this NPC field.

## Output
Do not include the field label."""
