"""
Prompts for POI (Point of Interest) field generation.
"""

from prompts.system_prompts import POI_SYSTEM_PROMPT


def get_poi_system_prompt() -> str:
    """Get the system prompt for POI generation."""
    return POI_SYSTEM_PROMPT


def build_poi_type_prompt(context: dict) -> str:
    """Build prompt for the POI Type field."""
    parts = []

    bubble = context.get("bubble", {})
    if bubble.get("landmark_features"):
        parts.append(f"## Bubble Landmarks\n{bubble['landmark_features'][:300]}...\n")
    if bubble.get("primary_biome"):
        parts.append(f"## Environment\n{bubble['primary_biome'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **POI Type**

Classify this Point of Interest:
- Settlement (village, town, city, outpost)
- Dungeon (ruins, cave system, fortress)
- Landmark (natural wonder, monument, magical site)
- Other (trade post, temple, academy, etc.)

Provide the type and a brief justification.

## Output
Provide the type classification. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_name_prompt(context: dict) -> str:
    """Build prompt for the POI Name field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("poi_type"):
        parts.append(f"## POI Type\n{completed['poi_type'][:200]}\n")

    bubble = context.get("bubble", {})
    if bubble.get("bubble_name"):
        parts.append(f"## Bubble\n{bubble['bubble_name'][:100]}\n")
    if bubble.get("mother_world"):
        parts.append(f"## Mother World\n{bubble['mother_world'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **POI Name**

Create a memorable name for this location:
- Should fit the culture/naming conventions of the Bubble
- Should hint at its nature or history
- Include any alternative names if appropriate

## Output
Provide the name and brief context. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_location_prompt(context: dict) -> str:
    """Build prompt for the POI Location field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("poi_type"):
        parts.append(f"## POI Type\n{completed['poi_type'][:150]}\n")
    if completed.get("poi_name"):
        parts.append(f"## POI Name\n{completed['poi_name'][:100]}\n")

    bubble = context.get("bubble", {})
    if bubble.get("landmark_features"):
        parts.append(f"## Landmarks\n{bubble['landmark_features'][:300]}...\n")
    if bubble.get("primary_biome"):
        parts.append(f"## Terrain\n{bubble['primary_biome'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **POI Location**

Describe where this POI is located:
- Position relative to known landmarks
- Geographic features around it
- How to find it / travel directions
- Any natural advantages or disadvantages of the location

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_description_prompt(context: dict) -> str:
    """Build prompt for the POI Description field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["poi_type", "poi_name", "poi_location"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    bubble = context.get("bubble", {})
    if bubble.get("mother_world"):
        parts.append(f"## Mother World\n{bubble['mother_world'][:150]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **POI Description**

Provide a vivid description of this location:
- What does a visitor see, hear, smell?
- Key architectural or natural features
- Atmosphere and mood
- Notable inhabitants or wildlife
- What makes it memorable?

## Output
Provide 2-3 paragraphs of evocative prose. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_faction_presence_prompt(context: dict) -> str:
    """Build prompt for the Faction Presence field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("poi_description"):
        parts.append(f"## POI Description\n{completed['poi_description'][:300]}...\n")

    bubble = context.get("bubble", {})
    # Would include faction info if available in bubble context

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Faction Presence**

Describe which factions have influence here:
- Who controls this location?
- Are there competing interests?
- What do various factions want from this place?
- Any neutral zones or contested areas?

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_current_issue_prompt(context: dict) -> str:
    """Build prompt for the Current Issue field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["poi_description", "faction_presence"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:250]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Current Issue**

What problem is this location currently facing?
- An immediate crisis or ongoing tension
- Something that could involve adventurers
- Stakes and consequences
- Who is affected and who benefits

This should create adventure opportunities.

## Output
Provide 1-2 paragraphs describing the issue. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_secrets_prompt(context: dict) -> str:
    """Build prompt for the Secrets field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["poi_description", "current_issue"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:250]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Secrets**

What hidden truths exist here?
- Something the public doesn't know
- A secret that could change everything
- Hidden areas or passages
- Dark history or buried scandals

Provide 2-3 secrets of varying significance.

## Output
Provide a list of secrets. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_hooks_prompt(context: dict) -> str:
    """Build prompt for the Hooks field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["current_issue", "secrets", "faction_presence"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Adventure Hooks**

Create 3-5 adventure hooks for this location:
- Each should be a compelling reason to visit
- Range from simple to complex
- Build on established issues and secrets
- Include different adventure types

## Output
Provide numbered adventure hooks. Do not include the field label.""")

    return "\n".join(parts)


def build_poi_encounter_table_prompt(context: dict) -> str:
    """Build prompt for the Encounter Table field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("poi_description"):
        parts.append(f"## Description\n{completed['poi_description'][:250]}...\n")

    bubble = context.get("bubble", {})
    # Would include monster/creature info if available

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Encounter Table**

Create a d6 or d8 encounter table:
- Mix of combat, social, and environmental encounters
- Should fit the location's nature
- Range of difficulty levels
- Some encounters should connect to hooks or issues

Format as a numbered list.

## Output
Provide an encounter table. Do not include the field label.""")

    return "\n".join(parts)


# =============================================================================
# Prompt Builder Mapping
# =============================================================================

POI_PROMPT_BUILDERS: dict[str, callable] = {
    "poi_type": build_poi_type_prompt,
    "poi_name": build_poi_name_prompt,
    "poi_location": build_poi_location_prompt,
    "poi_description": build_poi_description_prompt,
    "faction_presence": build_poi_faction_presence_prompt,
    "current_issue": build_poi_current_issue_prompt,
    "secrets": build_poi_secrets_prompt,
    "hooks": build_poi_hooks_prompt,
    "encounter_table": build_poi_encounter_table_prompt,
}


def get_poi_prompt(field_name: str, context: dict) -> str:
    """Get the prompt for a POI field."""
    builder = POI_PROMPT_BUILDERS.get(field_name)
    if builder:
        return builder(context)

    # Fallback
    return f"""## Your Task
Generate content for: **{field_name.replace('_', ' ').title()}**

Provide detailed content for this POI field.

## Output
Do not include the field label."""
