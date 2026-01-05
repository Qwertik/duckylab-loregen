"""
Prompts for Bubble field generation (Layers 1-2).
"""

from prompts.system_prompts import BUBBLE_SYSTEM_PROMPT


def get_bubble_system_prompt() -> str:
    """Get the system prompt for bubble generation."""
    return BUBBLE_SYSTEM_PROMPT


# =============================================================================
# Layer 1: Identity
# =============================================================================

def build_mother_world_prompt(context: dict) -> str:
    """Build prompt for the Mother World field."""
    parts = []

    # Include lore spine context
    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("mother_worlds"):
        parts.append(f"## Available Mother Worlds\n{lore_spine['mother_worlds'][:600]}\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Mother World**

Choose or define which Mother World this Bubble originated from:
- Select from the established Mother Worlds if available
- Or create a new one that fits the campaign's themes
- Describe key characteristics inherited from the Mother World
- Note any unique adaptations since the Convergence

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_the_taking_prompt(context: dict) -> str:
    """Build prompt for The Taking field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("mother_world"):
        parts.append(f"## Mother World\n{completed['mother_world'][:400]}\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("convergence"):
        parts.append(f"## The Convergence\n{lore_spine['convergence'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **The Taking**

Describe what was taken during the Convergence:
- What piece of the Mother World was pulled into the Bubble?
- Was it a region, city, kingdom, or something else?
- What was lost in the transition? What remained?
- How complete or fragmented is this piece?

Make it evocative and specific to this Bubble.

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_convergence_reaction_prompt(context: dict) -> str:
    """Build prompt for the Convergence Reaction field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("mother_world"):
        parts.append(f"## Mother World\n{completed['mother_world'][:300]}...\n")
    if completed.get("the_taking"):
        parts.append(f"## The Taking\n{completed['the_taking'][:300]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("convergence"):
        parts.append(f"## The Convergence\n{lore_spine['convergence'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Convergence Reaction**

Describe how the inhabitants reacted to the Convergence:
- What was the immediate response? Panic, awe, denial?
- How did different groups (leaders, common folk, religious figures) react?
- What myths or explanations emerged?
- How did this shape their current worldview?

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_time_perception_prompt(context: dict) -> str:
    """Build prompt for the Time Perception field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("mother_world"):
        parts.append(f"## Mother World\n{completed['mother_world'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("time_since"):
        parts.append(f"## Campaign Time Since\n{lore_spine['time_since'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Time Perception**

Define how this Bubble experiences time:
- How much time do inhabitants believe has passed since the Convergence?
- Does their perception match other Bubbles?
- Are there time anomalies within this Bubble?
- How has the passage of time affected their development?

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_bubble_name_prompt(context: dict) -> str:
    """Build prompt for the Bubble Name field."""
    parts = []

    completed = context.get("completed", {})
    # Include key identity fields for context
    for field in ["mother_world", "the_taking", "convergence_reaction"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    # Include existing bubble names to avoid duplicates
    existing_names = context.get("existing_bubble_names", [])
    if existing_names:
        parts.append(f"## Existing Bubble Names in This Campaign\nThese names are ALREADY USED - you MUST choose a DIFFERENT name:\n- " + "\n- ".join(existing_names) + "\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Bubble Name**

Create ONE memorable, evocative name for this Bubble.

## OUTPUT FORMAT (FOLLOW EXACTLY)

CORRECT FORMAT:
```
The Verdant Reach

Named for the vast green expanse that dominates the landscape. Some call it the Green Haven.
```

WRONG FORMAT (DO NOT DO THIS):
```
The shard is officially designated as The Verdant Reach, though among...
```

RULES:
1. Line 1: THE NAME ONLY (1-4 words). Start with the name, nothing else.
2. Line 2: Blank line
3. Lines 3+: Brief explanation (2-3 sentences max)
4. Do NOT start with prose like "The inhabitants...", "This bubble is called...", "Officially designated as..."
5. Do NOT reuse any existing bubble names listed above!

The FIRST WORD of your response must be part of the name (e.g., "The" or "Ironhold").""")

    return "\n".join(parts)


def build_bubble_size_prompt(context: dict) -> str:
    """Build prompt for the Bubble Size field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("the_taking"):
        parts.append(f"## The Taking\n{completed['the_taking'][:300]}...\n")
    if completed.get("bubble_name"):
        parts.append(f"## Bubble Name\n{completed['bubble_name'][:100]}\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Bubble Size**

Define the physical extent of this Bubble:
- How large is it? (days of travel, leagues, comparison to real geography)
- What are its boundaries like?
- Is there room for expansion or is it claustrophobic?
- How does the size affect daily life?

Use concrete, gameable terms.

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_boundary_nature_prompt(context: dict) -> str:
    """Build prompt for the Boundary Nature field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("bubble_size"):
        parts.append(f"## Bubble Size\n{completed['bubble_size'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("the_between"):
        parts.append(f"## The Between\n{lore_spine['the_between'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Boundary Nature**

Describe the edge of this Bubble:
- What happens at the boundaries?
- Can you see into The Between? What do you see?
- Is the boundary fixed or shifting?
- What dangers exist at the edge?
- Any legends or taboos about the boundary?

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_purpose_theory_prompt(context: dict) -> str:
    """Build prompt for the Purpose Theory field."""
    parts = []

    completed = context.get("completed", {})
    for field in ["mother_world", "the_taking", "convergence_reaction"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("purpose_theories"):
        parts.append(f"## Campaign-Wide Theories\n{lore_spine['purpose_theories'][:400]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Purpose Theory**

What do this Bubble's inhabitants believe about why they were taken?
- Do they accept any of the campaign-wide theories?
- Do they have their own unique theory?
- How does this belief affect their society and politics?
- Are there competing beliefs that cause tension?

## Output
Provide 2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


# =============================================================================
# Layer 2: Terrain
# =============================================================================

def build_primary_biome_prompt(context: dict) -> str:
    """Build prompt for the Primary Biome field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("mother_world"):
        parts.append(f"## Mother World\n{completed['mother_world'][:300]}...\n")
    if completed.get("the_taking"):
        parts.append(f"## The Taking\n{completed['the_taking'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Primary Biome**

Describe the dominant environment of this Bubble:
- What type of terrain dominates? (forest, desert, tundra, mountains, swamp, etc.)
- How does it reflect the Mother World's environment?
- What makes it unique or fantastical?
- How does it support (or challenge) the inhabitants?

Be specific and evocative.

## Output
Provide 2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_climate_anomaly_prompt(context: dict) -> str:
    """Build prompt for the Climate Anomaly field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("primary_biome"):
        parts.append(f"## Primary Biome\n{completed['primary_biome'][:300]}...\n")
    if completed.get("boundary_nature"):
        parts.append(f"## Boundary Nature\n{completed['boundary_nature'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Climate Anomaly**

Describe any unusual weather or climate patterns:
- What strange weather phenomena occur?
- Are there magical effects on climate?
- Seasonal oddities or missing seasons?
- How has the Convergence affected the climate?

If the climate is normal, explain why that's notable.

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_landmark_features_prompt(context: dict) -> str:
    """Build prompt for the Landmark Features field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("primary_biome"):
        parts.append(f"## Primary Biome\n{completed['primary_biome'][:300]}...\n")
    if completed.get("bubble_name"):
        parts.append(f"## Bubble Name\n{completed['bubble_name'][:100]}\n")
    if completed.get("the_taking"):
        parts.append(f"## The Taking\n{completed['the_taking'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Landmark Features**

List 3-5 major geographic features:
- Mountains, rivers, forests, ruins, magical phenomena
- Each should be nameable and memorable
- Include brief descriptions of each
- Note any that have special significance

These will be reference points for navigation and POIs.

## Output
Provide a formatted list of landmarks with descriptions. Do not include the field label.""")

    return "\n".join(parts)


def build_natural_resources_prompt(context: dict) -> str:
    """Build prompt for the Natural Resources field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("primary_biome"):
        parts.append(f"## Primary Biome\n{completed['primary_biome'][:200]}...\n")
    if completed.get("mother_world"):
        parts.append(f"## Mother World\n{completed['mother_world'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Natural Resources**

Describe what this Bubble produces:
- What valuable resources exist? (minerals, timber, food, magical materials)
- What is abundant vs. scarce?
- What do they trade with other Bubbles?
- Any unique resources that can only be found here?

Consider economic implications.

## Output
Provide 1-2 paragraphs or a structured list. Do not include the field label.""")

    return "\n".join(parts)


def build_terrain_hazards_prompt(context: dict) -> str:
    """Build prompt for the Terrain Hazards field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("primary_biome"):
        parts.append(f"## Primary Biome\n{completed['primary_biome'][:200]}...\n")
    if completed.get("climate_anomaly"):
        parts.append(f"## Climate Anomaly\n{completed['climate_anomaly'][:200]}...\n")
    if completed.get("landmark_features"):
        parts.append(f"## Landmark Features\n{completed['landmark_features'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Terrain Hazards**

List environmental dangers:
- Natural hazards (quicksand, avalanches, floods)
- Magical hazards (wild magic zones, corrupted areas)
- Convergence-related dangers
- Seasonal or periodic hazards

Provide 3-5 specific hazards with brief descriptions.

## Output
Provide a formatted list of hazards. Do not include the field label.""")

    return "\n".join(parts)


def build_travel_difficulty_prompt(context: dict) -> str:
    """Build prompt for the Travel Difficulty field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("bubble_size"):
        parts.append(f"## Bubble Size\n{completed['bubble_size'][:200]}...\n")
    if completed.get("primary_biome"):
        parts.append(f"## Primary Biome\n{completed['primary_biome'][:200]}...\n")
    if completed.get("terrain_hazards"):
        parts.append(f"## Terrain Hazards\n{completed['terrain_hazards'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Travel Difficulty**

Describe what it's like to travel through this Bubble:
- How long does it take to cross?
- What methods of travel work best?
- Are there roads, paths, or must travelers forge their own way?
- What should travelers prepare for?

Provide gameable information.

## Output
Provide 1-2 paragraphs with practical travel details. Do not include the field label.""")

    return "\n".join(parts)


# =============================================================================
# Prompt Builder Mapping
# =============================================================================

BUBBLE_PROMPT_BUILDERS: dict[str, callable] = {
    # Layer 1: Identity
    "mother_world": build_mother_world_prompt,
    "the_taking": build_the_taking_prompt,
    "convergence_reaction": build_convergence_reaction_prompt,
    "time_perception": build_time_perception_prompt,
    "bubble_name": build_bubble_name_prompt,
    "bubble_size": build_bubble_size_prompt,
    "boundary_nature": build_boundary_nature_prompt,
    "purpose_theory": build_purpose_theory_prompt,
    # Layer 2: Terrain
    "primary_biome": build_primary_biome_prompt,
    "climate_anomaly": build_climate_anomaly_prompt,
    "landmark_features": build_landmark_features_prompt,
    "natural_resources": build_natural_resources_prompt,
    "terrain_hazards": build_terrain_hazards_prompt,
    "travel_difficulty": build_travel_difficulty_prompt,
}


def get_bubble_prompt(field_name: str, context: dict) -> str:
    """Get the prompt for a bubble field."""
    builder = BUBBLE_PROMPT_BUILDERS.get(field_name)
    if builder:
        return builder(context)

    # Fallback for unknown fields
    return f"""## Your Task
Generate content for: **{field_name.replace('_', ' ').title()}**

Provide detailed, evocative content for this bubble field.
Consider the established lore spine and other bubble fields.

## Output
Do not include the field label."""
