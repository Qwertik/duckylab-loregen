"""
Prompts for Door field generation.

MVP: Only "open" status fields implemented.
Future: Add sealed and unknown status prompts.
"""

from prompts.system_prompts import DOOR_SYSTEM_PROMPT


def get_door_system_prompt() -> str:
    """Get the system prompt for door generation."""
    return DOOR_SYSTEM_PROMPT


# =============================================================================
# Door Identity Fields
# =============================================================================

def build_door_name_prompt(context: dict) -> str:
    """Build prompt for the Door Name field."""
    parts = []

    source_bubble = context.get("source_bubble", {})
    connected_bubble = context.get("connected_bubble", {})

    if source_bubble.get("bubble_name"):
        parts.append(f"## Source Bubble\n{source_bubble['bubble_name'][:200]}\n")
    if connected_bubble.get("bubble_name"):
        parts.append(f"## Connected Bubble\n{connected_bubble['bubble_name'][:200]}\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Door Name**

Remember: Doors are ornate double doors covered in mysterious runes that hint at what lies beyond.

Provide the name this Door is known by:
- **Primary Name**: What is the common name for this Door?
- **Origin**: Does the name reference the runes, the size of the doors, what was glimpsed in the carvings, or the first contact with the other side?
- **Both Sides**: Does each Bubble call it something different?
- **Nicknames**: Any informal names used by travelers, guards, or merchants?

The name should be memorable and evocative.

## Output
Provide the name and a brief explanation (2-3 sentences). Do not include the field label.""")

    return "\n".join(parts)


def build_door_appearance_prompt(context: dict) -> str:
    """Build prompt for the Door Appearance field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("door_name"):
        parts.append(f"## Door Name\n{completed['door_name'][:200]}\n")

    source_bubble = context.get("source_bubble", {})
    connected_bubble = context.get("connected_bubble", {})

    if source_bubble.get("primary_biome"):
        parts.append(f"## Source Environment\n{source_bubble['primary_biome'][:200]}...\n")
    if connected_bubble.get("primary_biome"):
        parts.append(f"## Connected Environment\n{connected_bubble['primary_biome'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("door_nature"):
        parts.append(f"## Door Nature (Campaign)\n{lore_spine['door_nature'][:300]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Door Appearance**

Remember: ALL Doors are ornate DOUBLE DOORS sized to the largest residents at time of creation.

**CRITICAL**: Each side of a Door is made from materials typical of the OTHER side's world. A door between a forest realm and a metal realm would appear wooden/organic on the metal side, and metallic on the forest side. The material itself is the first clue about the destination.

Describe this specific Door's appearance:
- **Scale**: How tall/wide? What creature size does it accommodate? (reflects original inhabitants)
- **Material (Source Side)**: What material is this side made of? (This should reflect what the CONNECTED Bubble uses for ornate craftswork - their wood, metal, stone, bone, crystal, chitin, etc.)
- **The Runes**: What symbols, carvings, or patterns cover the surface? What do they depict?
- **The Telling Imagery**: What scenes, creatures, or landscapes are carved/embossed that hint at life on the other side?
- **Atmosphere**: Any light, sound, temperature, or magical effects near the Door?
- **The Other Side**: Briefly note what material the door appears to be on the connected side (reflecting THIS Bubble's materials)

Be specific and evocative. The door's foreign material should intrigue and hint.

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_door_location_prompt(context: dict) -> str:
    """Build prompt for the Door Location field."""
    parts = []

    source_bubble = context.get("source_bubble", {})
    if source_bubble.get("landmark_features"):
        parts.append(f"## Source Landmarks\n{source_bubble['landmark_features'][:300]}...\n")
    if source_bubble.get("bubble_size"):
        parts.append(f"## Source Size\n{source_bubble['bubble_size'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Door Location**

Remember: Doors ALWAYS appear on the EDGES of a Bubble, never in the interior. They cannot be covered or hidden from existence, though access can be restricted.

Describe where this Door is located:
- **Edge Position**: Where on the Bubble's boundary did it appear? (cliff face, shoreline, mountain pass, forest edge, etc.)
- **Placement Type**: Is it in open wilderness, inside a cave/sewer, or did it split a building when it appeared?
- **Accessibility**: Easy to reach? Remote? Now fortified?
- **Nearby Landmarks**: What notable features are near the Door?
- **Discovery**: How do travelers find or navigate to it?
- **Infrastructure**: Has anything been built around it? (guard posts, inns, customs stations)

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


# =============================================================================
# Open Status Fields
# =============================================================================

def build_connected_summary_prompt(context: dict) -> str:
    """Build prompt for Connected Summary field."""
    parts = []

    connected_bubble = context.get("connected_bubble", {})
    if connected_bubble:
        parts.append("## Connected Bubble Details")
        for field_name in ["bubble_name", "mother_world", "primary_biome", "convergence_reaction"]:
            if connected_bubble.get(field_name):
                parts.append(f"**{field_name.replace('_', ' ').title()}**: {connected_bubble[field_name][:200]}...")
        parts.append("")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Connected Summary**

Remember: Before a Door is opened, scholars can study its runes and carvings to learn cryptic clues about the other side. After opening, direct contact provides more information.

Provide a summary of the connected Bubble from the source's perspective:
- **Pre-Opening Knowledge**: What did the Door's runes and carvings suggest before it was opened?
- **Current Understanding**: What do people now know after contact?
- **Rumors & Stories**: What tales do travelers bring back?
- **Sensory Experience**: What can be seen, heard, or smelled through the open Door?
- **Misconceptions**: What do locals wrongly believe about the other side?

This is what inhabitants of the source Bubble believe about the destination.

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_relation_history_prompt(context: dict) -> str:
    """Build prompt for Relation History field."""
    parts = []

    source_bubble = context.get("source_bubble", {})
    connected_bubble = context.get("connected_bubble", {})

    if source_bubble.get("convergence_reaction"):
        parts.append(f"## Source Convergence Reaction\n{source_bubble['convergence_reaction'][:200]}...\n")
    if connected_bubble.get("convergence_reaction"):
        parts.append(f"## Connected Convergence Reaction\n{connected_bubble['convergence_reaction'][:200]}...\n")

    lore_spine = context.get("lore_spine", {})
    if lore_spine.get("time_since"):
        parts.append(f"## Time Since Convergence\n{lore_spine['time_since'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Relation History**

Describe the historical relationship between these two Bubbles:
- When did they first make contact?
- Early relations (hostile? friendly? cautious?)
- Major historical events between them
- How has the relationship evolved?
- Current state of relations

## Output
Provide 2-3 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_exports_prompt(context: dict) -> str:
    """Build prompt for Exports field."""
    parts = []

    source_bubble = context.get("source_bubble", {})
    if source_bubble.get("natural_resources"):
        parts.append(f"## Source Resources\n{source_bubble['natural_resources'][:300]}...\n")

    completed = context.get("completed", {})
    if completed.get("relation_history"):
        parts.append(f"## Relation History\n{completed['relation_history'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Exports**

What does the source Bubble export through this Door?
- Primary trade goods
- Unique products only found here
- Services or knowledge exported
- Volume and frequency of trade

## Output
Provide a structured list or 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_imports_prompt(context: dict) -> str:
    """Build prompt for Imports field."""
    parts = []

    connected_bubble = context.get("connected_bubble", {})
    if connected_bubble.get("natural_resources"):
        parts.append(f"## Connected Resources\n{connected_bubble['natural_resources'][:300]}...\n")

    completed = context.get("completed", {})
    if completed.get("exports"):
        parts.append(f"## Our Exports\n{completed['exports'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Imports**

What does the source Bubble import through this Door?
- Primary goods received
- Critical supplies or rare materials
- Services or knowledge imported
- What would be missed if trade stopped?

## Output
Provide a structured list or 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_traffic_level_prompt(context: dict) -> str:
    """Build prompt for Traffic Level field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("exports"):
        parts.append(f"## Exports\n{completed['exports'][:150]}...\n")
    if completed.get("imports"):
        parts.append(f"## Imports\n{completed['imports'][:150]}...\n")
    if completed.get("relation_history"):
        parts.append(f"## Relation History\n{completed['relation_history'][:150]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Traffic Level**

Describe the volume of travel through this Door:
- How busy is the crossing? (constant, regular, occasional, rare)
- Who typically crosses? (merchants, diplomats, refugees, adventurers)
- Peak times and slow periods
- Infrastructure to handle traffic (customs, roads, inns)

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_controller_prompt(context: dict) -> str:
    """Build prompt for Controller field."""
    parts = []

    source_bubble = context.get("source_bubble", {})
    completed = context.get("completed", {})

    if completed.get("door_location"):
        parts.append(f"## Door Location\n{completed['door_location'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Controller**

Remember: Doors CANNOT be closed once opened - they remain permanently open. Control means controlling ACCESS, not the Door itself. The Door cannot be moved, blocked, or covered - but approaches can be fortified.

Who controls access from the source side?
- **Authority**: Which faction, government, or organization claims control?
- **Enforcement**: How do they control traffic? (guards, walls around the approach, checkpoints)
- **Fees & Restrictions**: Taxes, permits, banned goods, forbidden travelers?
- **Competing Claims**: Are there disputes over who should control access?
- **Enforcement Failures**: Can smugglers or others bypass control?
- **Unauthorized Crossers**: What happens to those who slip through?

## Output
Provide 1-2 paragraphs. Do not include the field label.""")

    return "\n".join(parts)


def build_active_accords_prompt(context: dict) -> str:
    """Build prompt for Active Accords field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("relation_history"):
        parts.append(f"## Relation History\n{completed['relation_history'][:250]}...\n")
    if completed.get("controller"):
        parts.append(f"## Controller\n{completed['controller'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Active Accords**

What formal agreements govern this Door?
- Treaties between the Bubbles
- Trade agreements
- Mutual defense pacts
- Cultural exchange programs
- Notable restrictions or permissions

List 2-4 key accords with brief descriptions.

## Output
Provide a structured list. Do not include the field label.""")

    return "\n".join(parts)


def build_active_tensions_prompt(context: dict) -> str:
    """Build prompt for Active Tensions field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("relation_history"):
        parts.append(f"## Relation History\n{completed['relation_history'][:200]}...\n")
    if completed.get("active_accords"):
        parts.append(f"## Active Accords\n{completed['active_accords'][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Active Tensions**

What current conflicts or disagreements exist?
- Trade disputes
- Cultural or religious friction
- Historical grievances
- Resource competition
- Political disagreements

These should create adventure hooks.

## Output
Provide 2-3 specific tensions with brief descriptions. Do not include the field label.""")

    return "\n".join(parts)


def build_recent_incidents_prompt(context: dict) -> str:
    """Build prompt for Recent Incidents field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("active_tensions"):
        parts.append(f"## Active Tensions\n{completed['active_tensions'][:250]}...\n")
    if completed.get("traffic_level"):
        parts.append(f"## Traffic Level\n{completed['traffic_level'][:150]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Recent Incidents**

What has happened recently at or near this Door?
- Smuggling operations discovered
- Diplomatic incidents
- Monster attacks
- Trade disputes escalating
- Mysterious events

Provide 2-3 recent events that could involve the party.

## Output
Provide specific incidents with brief descriptions. Do not include the field label.""")

    return "\n".join(parts)


def build_cross_border_npcs_prompt(context: dict) -> str:
    """Build prompt for Cross-Border NPCs field."""
    parts = []

    completed = context.get("completed", {})
    if completed.get("controller"):
        parts.append(f"## Controller\n{completed['controller'][:200]}...\n")
    if completed.get("traffic_level"):
        parts.append(f"## Traffic Level\n{completed['traffic_level'][:150]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Cross-Border NPCs**

Who are the notable figures at this crossing?
- Border officials or guards
- Regular merchants or traders
- Smugglers or criminals
- Diplomats or messengers
- Guides who know both sides

Provide 3-4 NPC concepts with brief descriptions.

## Output
Provide a list of NPC concepts. Do not include the field label.""")

    return "\n".join(parts)


def build_door_adventure_hooks_prompt(context: dict) -> str:
    """Build prompt for Door Adventure Hooks field."""
    parts = []

    completed = context.get("completed", {})
    # Include various completed fields for context
    for field in ["active_tensions", "recent_incidents", "cross_border_npcs"]:
        if completed.get(field):
            parts.append(f"## {field.replace('_', ' ').title()}\n{completed[field][:200]}...\n")

    if context.get("user_seed"):
        parts.append(f"## User Seeds\nIncorporate: {context['user_seed']}\n")

    parts.append("""## Your Task
Generate content for: **Adventure Hooks**

Create 3-5 adventure hooks centered on this Door:
- Each should be a compelling situation
- Range from simple to complex
- Include different types (investigation, combat, diplomacy, heist)
- Build on the established tensions and incidents

## Output
Provide numbered adventure hooks with brief descriptions. Do not include the field label.""")

    return "\n".join(parts)


# =============================================================================
# Prompt Builder Mapping
# =============================================================================

DOOR_PROMPT_BUILDERS: dict[str, callable] = {
    # Identity
    "door_name": build_door_name_prompt,
    "door_appearance": build_door_appearance_prompt,
    "door_location": build_door_location_prompt,
    # Open Status
    "connected_summary": build_connected_summary_prompt,
    "relation_history": build_relation_history_prompt,
    "exports": build_exports_prompt,
    "imports": build_imports_prompt,
    "traffic_level": build_traffic_level_prompt,
    "controller": build_controller_prompt,
    "active_accords": build_active_accords_prompt,
    "active_tensions": build_active_tensions_prompt,
    "recent_incidents": build_recent_incidents_prompt,
    "cross_border_npcs": build_cross_border_npcs_prompt,
    "door_adventure_hooks": build_door_adventure_hooks_prompt,
}


def get_door_prompt(field_name: str, context: dict) -> str:
    """Get the prompt for a door field."""
    builder = DOOR_PROMPT_BUILDERS.get(field_name)
    if builder:
        return builder(context)

    # Fallback for unknown fields
    return f"""## Your Task
Generate content for: **{field_name.replace('_', ' ').title()}**

Provide detailed content for this Door field.
Consider the source and connected Bubbles.

## Output
Do not include the field label."""
