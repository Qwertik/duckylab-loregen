"""
Bubbles page - Create and edit world fragments.
"""

import streamlit as st

from models.database import init_db
from services.campaign_service import CampaignService
from services.field_service import FieldService
from services.generation_service import GenerationService, generate_field_safe
from services.context_builder import ContextBuilder
from schemas.field_schemas import BUBBLE_FIELDS
from components.field_editor import field_editor, field_progress_bar, layer_tab_header
from components.export_controls import export_section
from components.image_generator import entity_image_section
from services.export_service import ExportService
from services.image_generation_service import ImageGenerationService
from prompts.bubble_prompts import get_bubble_prompt, get_bubble_system_prompt
from utils.formatters import extract_bubble_name, extract_door_name


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="Bubbles - Bubble Worlds",
    page_icon="🫧",
    layout="wide",
)

# Check for active campaign
if "current_campaign_id" not in st.session_state:
    st.error("No campaign selected. Please select a campaign first.")
    if st.button("Go to Home"):
        st.switch_page("pages/1_🏠_Home.py")
    st.stop()

campaign_id = st.session_state["current_campaign_id"]
campaign_name = st.session_state.get("current_campaign_name", "Unknown")

# Initialize services
campaign_service = CampaignService()
field_service = FieldService()
gen_service = GenerationService()
context_builder = ContextBuilder()
image_service = ImageGenerationService()

# Get campaign
campaign = campaign_service.get_campaign(campaign_id)
if not campaign:
    st.error("Campaign not found.")
    st.stop()

# Get lore spine for context
lore_spine = campaign_service.get_lore_spine(campaign_id)
lore_spine_context = {}
if lore_spine:
    lore_spine_context = {f.field_name: f.content for f in lore_spine.fields if f.content}

# Page header
st.title(f"🫧 Bubbles: {campaign_name}")

# Get all bubbles for this campaign
bubbles = campaign_service.get_all_bubbles(campaign_id)


# Organize fields by layer
def get_layer_fields(layer: int) -> list:
    """Get fields for a specific layer."""
    return [f for f in BUBBLE_FIELDS if f["layer"] == layer]


LAYER_NAMES = {
    1: "Identity",
    2: "Terrain",
    3: "Fauna & Flora",
    4: "Monsters",
    5: "Peoples",
    6: "Factions",
    7: "Issues",
}


def get_existing_bubble_names(exclude_bubble_id: str | None = None) -> list[str]:
    """Get names of all existing bubbles in this campaign (for avoiding duplicates)."""
    names = []
    for bubble in bubbles:
        if exclude_bubble_id and bubble.id == exclude_bubble_id:
            continue
        name_field = next(
            (f for f in bubble.fields if f.field_name == "bubble_name" and f.content),
            None
        )
        if name_field:
            # Extract the actual name using our formatter
            extracted = extract_bubble_name(name_field.content)
            if extracted:
                names.append(extracted)
    return names


# Sidebar: Bubble list and creation
with st.sidebar:
    st.markdown(f"**Campaign:** {campaign_name}")
    st.markdown("---")

    st.subheader("Your Bubbles")

    if bubbles:
        for bubble in bubbles:
            # Count completed fields
            completed = sum(1 for f in bubble.fields if f.content)
            total = len(BUBBLE_FIELDS)

            col1, col2 = st.columns([3, 1])
            with col1:
                bubble_label = f"Bubble {bubble.id[:8]}"
                # Try to get the bubble_name field
                name_field = next((f for f in bubble.fields if f.field_name == "bubble_name" and f.content), None)
                if name_field:
                    bubble_label = extract_bubble_name(name_field.content)[:30]

                if st.button(
                    f"🫧 {bubble_label}",
                    key=f"select_{bubble.id}",
                    use_container_width=True,
                ):
                    st.session_state["current_bubble_id"] = bubble.id
                    st.rerun()

            with col2:
                st.caption(f"{completed}/{total}")

    else:
        st.info("No bubbles yet. Create one below!")

    st.markdown("---")

    # Create new bubble
    st.subheader("Create Bubble")
    if st.button("➕ New Bubble", use_container_width=True):
        new_bubble = campaign_service.create_bubble(campaign_id)
        st.session_state["current_bubble_id"] = new_bubble.id
        st.success("Created new bubble!")
        st.rerun()


# Main content area
if "current_bubble_id" not in st.session_state:
    if bubbles:
        st.session_state["current_bubble_id"] = bubbles[0].id
    else:
        st.info("👈 Create a bubble to get started!")
        st.stop()

# Get current bubble
current_bubble = campaign_service.get_bubble(st.session_state["current_bubble_id"])
if not current_bubble:
    st.error("Bubble not found.")
    del st.session_state["current_bubble_id"]
    st.rerun()

# Bubble header with delete option
header_cols = st.columns([6, 1])
with header_cols[0]:
    # Get bubble name if available
    name_field = next(
        (f for f in current_bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    bubble_display_name = extract_bubble_name(name_field.content) if name_field else f"Bubble {current_bubble.id[:8]}"
    st.subheader(f"Editing: {bubble_display_name}")

with header_cols[1]:
    if st.button("🗑️ Delete", key="delete_bubble", help="Delete this bubble"):
        st.session_state["confirm_delete_bubble"] = current_bubble.id

# Delete confirmation
if st.session_state.get("confirm_delete_bubble") == current_bubble.id:
    st.warning("⚠️ Are you sure you want to delete this bubble? This cannot be undone.")
    del_cols = st.columns(2)
    with del_cols[0]:
        if st.button("Yes, Delete", type="primary", use_container_width=True):
            campaign_service.delete_bubble(current_bubble.id)
            del st.session_state["current_bubble_id"]
            del st.session_state["confirm_delete_bubble"]
            st.rerun()
    with del_cols[1]:
        if st.button("Cancel", use_container_width=True):
            del st.session_state["confirm_delete_bubble"]
            st.rerun()


# Image generation section
def on_generate_bubble_image():
    """Trigger bubble image generation."""
    st.session_state["generating_bubble_image"] = True


def on_delete_bubble_image():
    """Delete current bubble image."""
    if current_bubble.image_path:
        image_service.delete_image(current_bubble.image_path)
        campaign_service.update_bubble_image(current_bubble.id, None, None)
        st.rerun()


# Check for pending image generation
if st.session_state.get("generating_bubble_image"):
    with st.spinner("Generating bubble image..."):
        # Build context from completed fields
        image_context = {
            f.field_name: f.content
            for f in current_bubble.fields
            if f.content
        }

        try:
            image_path, prompt = image_service.generate_bubble_image(
                bubble_id=current_bubble.id,
                context=image_context,
            )
            campaign_service.update_bubble_image(
                current_bubble.id,
                image_path,
                prompt,
            )
            st.success("Image generated successfully!")
        except Exception as e:
            st.error(f"Image generation failed: {e}")

    st.session_state["generating_bubble_image"] = False
    st.rerun()


# Check if generation should be disabled
has_primary_biome = any(
    f.field_name == "primary_biome" and f.content
    for f in current_bubble.fields
)
image_disabled = not has_primary_biome
image_disabled_reason = "Generate the Primary Biome field first" if image_disabled else ""

# Display image section
entity_image_section(
    entity_type="bubble",
    entity_id=current_bubble.id,
    entity_name=bubble_display_name,
    image_path=current_bubble.image_path,
    image_generated_at=current_bubble.image_generated_at.isoformat() if current_bubble.image_generated_at else None,
    on_generate=on_generate_bubble_image,
    on_delete=on_delete_bubble_image,
    generation_disabled=image_disabled,
    disabled_reason=image_disabled_reason,
    key_prefix="bubble_",
)

st.markdown("---")

# Get existing fields
existing_fields = {f.field_name: f for f in current_bubble.fields}

# Overall progress
completed_count = sum(1 for f in current_bubble.fields if f.content)
total_count = len(BUBBLE_FIELDS)
field_progress_bar(completed_count, total_count, "Overall Progress")

st.markdown("---")


# Callbacks
def on_generate(field_name: str, user_input: str | None):
    """Handle field generation."""
    st.session_state[f"generating_bubble_{field_name}"] = True
    st.session_state[f"pending_bubble_input_{field_name}"] = user_input


def on_lock(field_name: str, locked: bool):
    """Handle field lock toggle."""
    field_service.lock_field("bubble", current_bubble.id, field_name, locked)
    st.rerun()


def on_edit(field_name: str, new_content: str):
    """Handle content edit."""
    existing = existing_fields.get(field_name)
    field_service.save_field(
        entity_type="bubble",
        entity_id=current_bubble.id,
        field_name=field_name,
        content=new_content,
        user_input=existing.user_input if existing else None,
        input_mode="full",
    )
    st.rerun()


# Check for pending generation
for field_schema in BUBBLE_FIELDS:
    field_name = field_schema["name"]

    if st.session_state.get(f"generating_bubble_{field_name}"):
        user_input = st.session_state.get(f"pending_bubble_input_{field_name}")

        with st.spinner(f"Generating {field_schema['label']}..."):
            # Build context
            completed_fields = {
                f.field_name: f.content
                for f in current_bubble.fields
                if f.content and f.field_name != field_name
            }

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "user_seed": user_input,
                "mode": "seed" if user_input else "auto",
                "existing_bubble_names": get_existing_bubble_names(current_bubble.id),
            }

            # Get prompt
            prompt = get_bubble_prompt(field_name, context)
            system_prompt = get_bubble_system_prompt()

            # Generate using our prompt (which includes existing_bubble_names)
            content, error = generate_field_safe(prompt, system_prompt)

            if error:
                st.error(f"Generation failed: {error}")
            else:
                # Save to database manually since we bypassed generate_single_field
                field_service.save_field(
                    entity_type="bubble",
                    entity_id=current_bubble.id,
                    field_name=field_name,
                    content=content,
                    user_input=user_input,
                    input_mode="seed" if user_input else "auto",
                )
                st.success(f"Generated {field_schema['label']}")

        # Clear generation flag
        st.session_state[f"generating_bubble_{field_name}"] = False
        st.rerun()


# Layer tabs (only show Layers 1-2 for MVP)
available_layers = [1, 2]  # MVP: Only layers 1-2
tabs = st.tabs([f"Layer {i}: {LAYER_NAMES[i]}" for i in available_layers])

for tab_idx, layer in enumerate(available_layers):
    with tabs[tab_idx]:
        layer_fields = get_layer_fields(layer)

        # Layer progress
        layer_completed = sum(
            1 for f in layer_fields
            if f["name"] in existing_fields and existing_fields[f["name"]].content
        )
        layer_tab_header(layer, LAYER_NAMES[layer], layer_completed, len(layer_fields))

        # Render field editors for this layer
        for field_schema in layer_fields:
            field_name = field_schema["name"]
            existing = existing_fields.get(field_name)

            # Build context preview
            completed_fields = {
                f.field_name: f.content
                for f in current_bubble.fields
                if f.content and f.field_order < field_schema["order"]
            }

            context_preview = context_builder.format_context_preview(
                lore_spine=lore_spine_context,
                upstream={},
                completed=completed_fields,
            )

            field_editor(
                field_name=field_name,
                field_label=field_schema["label"],
                field_description=field_schema["description"],
                current_content=existing.content if existing else None,
                user_input=existing.user_input if existing else None,
                is_locked=existing.is_locked if existing else False,
                on_generate=on_generate,
                on_lock=on_lock,
                on_edit=on_edit,
                context_preview=context_preview if (lore_spine_context or completed_fields) else None,
                key_prefix=f"bubble_{layer}_",
            )

        # Layer bulk generation
        st.markdown("---")
        remaining = [
            f["name"] for f in layer_fields
            if f["name"] not in existing_fields or not existing_fields[f["name"]].content
        ]

        if remaining:
            if st.button(
                f"🚀 Generate All Layer {layer} ({len(remaining)} fields)",
                key=f"bulk_layer_{layer}",
                use_container_width=True,
            ):
                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, field_name in enumerate(remaining):
                    field_schema = next(f for f in layer_fields if f["name"] == field_name)

                    status_text.text(f"Generating {field_schema['label']}...")
                    progress_bar.progress((i + 1) / len(remaining))

                    # Build context
                    completed_fields = field_service.get_completed_fields("bubble", current_bubble.id)

                    context = {
                        "completed": completed_fields,
                        "lore_spine": lore_spine_context,
                        "user_seed": None,
                        "mode": "auto",
                        "existing_bubble_names": get_existing_bubble_names(current_bubble.id),
                    }

                    prompt = get_bubble_prompt(field_name, context)
                    system_prompt = get_bubble_system_prompt()

                    content, error = gen_service.generate_single_field(
                        entity_type="bubble",
                        entity_id=current_bubble.id,
                        campaign_id=campaign_id,
                        field_name=field_name,
                        system_prompt=system_prompt,
                    )

                    if error:
                        st.warning(f"Failed to generate {field_schema['label']}: {error}")

                status_text.text("Generation complete!")
                st.success(f"Layer {layer} generation complete!")
                st.rerun()
        else:
            st.success(f"✅ Layer {layer} complete!")


# Export section
st.markdown("---")

# Get connected resources for export
doors = campaign_service.get_bubble_doors(current_bubble.id)
door_names = []
for door in doors:
    door_name_field = next(
        (f for f in door.fields if f.field_name == "door_name" and f.content),
        None
    )
    door_name = extract_door_name(door_name_field.content) if door_name_field else f"Door {door.id[:8]}"

    connected_name = None
    if door.connected_bubble_id:
        connected_bubble = campaign_service.get_bubble(door.connected_bubble_id)
        if connected_bubble:
            connected_name_field = next(
                (f for f in connected_bubble.fields if f.field_name == "bubble_name" and f.content),
                None
            )
            connected_name = extract_bubble_name(connected_name_field.content) if connected_name_field else f"Bubble {connected_bubble.id[:8]}"

    door_names.append((door_name, connected_name))

pois = campaign_service.get_bubble_pois(current_bubble.id)
poi_names = []
for poi in pois:
    poi_name_field = next(
        (f for f in poi.fields if f.field_name == "poi_name" and f.content),
        None
    )
    poi_name = poi_name_field.content.split("\n")[0][:50] if poi_name_field else f"POI {poi.id[:8]}"

    poi_type_field = next(
        (f for f in poi.fields if f.field_name == "poi_type" and f.content),
        None
    )
    poi_type = poi_type_field.content.split("\n")[0] if poi_type_field else None

    poi_names.append((poi_name, poi_type))

npcs = campaign_service.get_bubble_npcs(current_bubble.id)
npc_names = []
for npc in npcs:
    npc_name_field = next(
        (f for f in npc.fields if f.field_name == "npc_name" and f.content),
        None
    )
    npc_name = npc_name_field.content.split("\n")[0][:50] if npc_name_field else f"NPC {npc.id[:8]}"
    npc_names.append(npc_name)

# Generate markdown content
export_service = ExportService()
markdown_content = export_service.export_bubble_markdown(
    bubble=current_bubble,
    door_names=door_names,
    poi_names=poi_names,
    npc_names=npc_names,
)

export_section(
    entity_type="Bubble",
    entity_name=bubble_display_name,
    markdown_content=markdown_content,
    key_prefix="bubble_export",
)


# Navigation
st.markdown("---")
nav_cols = st.columns(2)
with nav_cols[0]:
    if st.button("← Back to Lore Spine", use_container_width=True):
        st.switch_page("pages/2_📜_Lore_Spine.py")
with nav_cols[1]:
    if st.button("Continue to Doors →", use_container_width=True):
        st.switch_page("pages/4_🚪_Doors.py")
