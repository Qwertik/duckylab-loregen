"""
Doors page - Create and edit connections between Bubbles.
"""

import streamlit as st

from models.database import init_db
from models.door import Door
from services.campaign_service import CampaignService
from services.field_service import FieldService
from services.generation_service import GenerationService
from services.context_builder import ContextBuilder
from schemas.field_schemas import DOOR_OPEN_FIELDS, DOOR_IDENTITY_FIELDS
from components.field_editor import field_editor, field_progress_bar
from components.door_summary import door_connection_display
from components.export_controls import export_section
from services.export_service import ExportService
from prompts.door_prompts import get_door_prompt, get_door_system_prompt
from utils.formatters import extract_bubble_name, extract_door_name


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="Doors - Bubble Worlds",
    page_icon="🚪",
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

# Get campaign and lore spine
campaign = campaign_service.get_campaign(campaign_id)
if not campaign:
    st.error("Campaign not found.")
    st.stop()

lore_spine = campaign_service.get_lore_spine(campaign_id)
lore_spine_context = {}
if lore_spine:
    lore_spine_context = {f.field_name: f.content for f in lore_spine.fields if f.content}

# Get all bubbles and doors
bubbles = campaign_service.get_all_bubbles(campaign_id)

# Page header
st.title(f"🚪 Doors: {campaign_name}")

# Check if we have bubbles
if not bubbles:
    st.warning("You need at least one Bubble to create Doors.")
    if st.button("Create a Bubble →"):
        st.switch_page("pages/3_🫧_Bubbles.py")
    st.stop()

# Get all doors across all bubbles
all_doors = []
for bubble in bubbles:
    doors = campaign_service.get_bubble_doors(bubble.id)
    all_doors.extend(doors)


# Helper to get bubble name
def get_bubble_name(bubble) -> str:
    """Get the display name for a bubble."""
    name_field = next(
        (f for f in bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    if name_field:
        return extract_bubble_name(name_field.content)[:30]
    return f"Bubble {bubble.id[:8]}"


def get_bubble_context(bubble) -> dict:
    """Get relevant fields from a bubble for door context."""
    return {f.field_name: f.content for f in bubble.fields if f.content}


# Create bubble name lookup
bubble_lookup = {b.id: b for b in bubbles}
bubble_names = {b.id: get_bubble_name(b) for b in bubbles}

# Sidebar: Door list and creation
with st.sidebar:
    st.markdown(f"**Campaign:** {campaign_name}")
    st.markdown("---")

    st.subheader("Your Doors")

    if all_doors:
        for door in all_doors:
            # Get door name if available
            name_field = next(
                (f for f in door.fields if f.field_name == "door_name" and f.content),
                None
            )
            door_label = extract_door_name(name_field.content)[:25] if name_field else f"Door {door.id[:8]}"

            # Get source bubble name
            source_name = bubble_names.get(door.bubble_id, "Unknown")

            # Status icon
            status_icons = {"open": "🚪", "sealed": "🔒", "unknown": "❓"}
            icon = status_icons.get(door.status, "🚪")

            col1, col2 = st.columns([4, 1])
            with col1:
                if st.button(
                    f"{icon} {door_label}",
                    key=f"select_door_{door.id}",
                    use_container_width=True,
                    help=f"From: {source_name}",
                ):
                    st.session_state["current_door_id"] = door.id
                    st.rerun()

            with col2:
                completed = sum(1 for f in door.fields if f.content)
                st.caption(f"{completed}")

    else:
        st.info("No doors yet. Create one below!")

    st.markdown("---")

    # Create new door
    st.subheader("Create Door")

    source_options = [f"{get_bubble_name(b)} ({b.id[:8]})" for b in bubbles]
    source_selection = st.selectbox(
        "Source Bubble",
        options=source_options,
        key="new_door_source",
    )

    # Get selected source bubble ID
    source_idx = source_options.index(source_selection) if source_selection else 0
    source_bubble_id = bubbles[source_idx].id if bubbles else None

    # Door status (MVP: only open)
    door_status = st.selectbox(
        "Status",
        options=["open"],  # MVP: only open. Future: sealed, unknown
        key="new_door_status",
        help="Open: Known connection. Sealed/Unknown coming in future updates.",
    )

    # Connected bubble (only for open doors)
    connected_bubble_id = None
    if door_status == "open":
        # Filter out source bubble from connection options
        connect_options = [b for b in bubbles if b.id != source_bubble_id]
        if connect_options:
            connect_names = [f"{get_bubble_name(b)} ({b.id[:8]})" for b in connect_options]
            connect_selection = st.selectbox(
                "Connected Bubble",
                options=connect_names,
                key="new_door_connected",
            )
            connect_idx = connect_names.index(connect_selection) if connect_selection else 0
            connected_bubble_id = connect_options[connect_idx].id
        else:
            st.warning("Need another bubble to connect to.")
            connected_bubble_id = None

    if st.button("➕ Create Door", use_container_width=True, disabled=not source_bubble_id):
        new_door = campaign_service.create_door(
            bubble_id=source_bubble_id,
            name="New Door",
            connected_bubble_id=connected_bubble_id,
            status=door_status,
        )
        st.session_state["current_door_id"] = new_door.id
        st.success("Created new door!")
        st.rerun()


# Main content area
if "current_door_id" not in st.session_state:
    if all_doors:
        st.session_state["current_door_id"] = all_doors[0].id
    else:
        st.info("👈 Create a door to get started!")
        st.stop()

# Get current door
current_door = campaign_service.get_door(st.session_state["current_door_id"])
if not current_door:
    st.error("Door not found.")
    del st.session_state["current_door_id"]
    st.rerun()

# Door header with delete option
header_cols = st.columns([6, 1])
with header_cols[0]:
    name_field = next(
        (f for f in current_door.fields if f.field_name == "door_name" and f.content),
        None
    )
    door_display_name = extract_door_name(name_field.content) if name_field else f"Door {current_door.id[:8]}"
    st.subheader(f"Editing: {door_display_name}")

with header_cols[1]:
    if st.button("🗑️ Delete", key="delete_door", help="Delete this door"):
        st.session_state["confirm_delete_door"] = current_door.id

# Delete confirmation
if st.session_state.get("confirm_delete_door") == current_door.id:
    st.warning("⚠️ Delete this door?")
    del_cols = st.columns(2)
    with del_cols[0]:
        if st.button("Yes, Delete", type="primary", use_container_width=True):
            campaign_service.delete_door(current_door.id)
            del st.session_state["current_door_id"]
            del st.session_state["confirm_delete_door"]
            st.rerun()
    with del_cols[1]:
        if st.button("Cancel", use_container_width=True):
            del st.session_state["confirm_delete_door"]
            st.rerun()

# Get bubble contexts
source_bubble = bubble_lookup.get(current_door.bubble_id)
connected_bubble = bubble_lookup.get(current_door.connected_bubble_id) if current_door.connected_bubble_id else None

source_bubble_context = get_bubble_context(source_bubble) if source_bubble else {}
connected_bubble_context = get_bubble_context(connected_bubble) if connected_bubble else {}

# Display connection info
door_connection_display(
    source_bubble=source_bubble_context,
    connected_bubble=connected_bubble_context,
    status=current_door.status,
)

st.markdown("---")

# Get existing fields
existing_fields = {f.field_name: f for f in current_door.fields}

# Determine which fields to show based on status
if current_door.status == "open":
    all_door_fields = DOOR_IDENTITY_FIELDS + DOOR_OPEN_FIELDS
else:
    # MVP: Only open status. Future: Add sealed/unknown fields
    all_door_fields = DOOR_IDENTITY_FIELDS

# Overall progress
completed_count = sum(1 for f in current_door.fields if f.content)
total_count = len(all_door_fields)
field_progress_bar(completed_count, total_count, "Door Progress")

st.markdown("---")


# Callbacks
def on_generate(field_name: str, user_input: str | None):
    """Handle field generation."""
    st.session_state[f"generating_door_{field_name}"] = True
    st.session_state[f"pending_door_input_{field_name}"] = user_input


def on_lock(field_name: str, locked: bool):
    """Handle field lock toggle."""
    field_service.lock_field("door", current_door.id, field_name, locked)
    st.rerun()


def on_edit(field_name: str, new_content: str):
    """Handle content edit."""
    existing = existing_fields.get(field_name)
    field_service.save_field(
        entity_type="door",
        entity_id=current_door.id,
        field_name=field_name,
        content=new_content,
        user_input=existing.user_input if existing else None,
        input_mode="full",
    )
    st.rerun()


# Check for pending generation
for field_schema in all_door_fields:
    field_name = field_schema["name"]

    if st.session_state.get(f"generating_door_{field_name}"):
        user_input = st.session_state.get(f"pending_door_input_{field_name}")

        with st.spinner(f"Generating {field_schema['label']}..."):
            # Build context
            completed_fields = {
                f.field_name: f.content
                for f in current_door.fields
                if f.content and f.field_name != field_name
            }

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "source_bubble": source_bubble_context,
                "connected_bubble": connected_bubble_context,
                "user_seed": user_input,
                "mode": "seed" if user_input else "auto",
            }

            # Get prompt
            prompt = get_door_prompt(field_name, context)
            system_prompt = get_door_system_prompt()

            # Generate
            content, error = gen_service.generate_single_field(
                entity_type="door",
                entity_id=current_door.id,
                campaign_id=campaign_id,
                field_name=field_name,
                user_input=user_input,
                system_prompt=system_prompt,
            )

            if error:
                st.error(f"Generation failed: {error}")
            else:
                st.success(f"Generated {field_schema['label']}")

        # Clear generation flag
        st.session_state[f"generating_door_{field_name}"] = False
        st.rerun()


# Tabs for field categories
identity_tab, open_tab = st.tabs(["🚪 Door Identity", "🔓 Open Status"])

with identity_tab:
    st.markdown("### Door Identity")
    st.caption("Basic information about this door.")

    for field_schema in DOOR_IDENTITY_FIELDS:
        field_name = field_schema["name"]
        existing = existing_fields.get(field_name)

        # Build context preview
        completed_fields = {
            f.field_name: f.content
            for f in current_door.fields
            if f.content and f.field_order < field_schema["order"]
        }

        context_preview = context_builder.format_context_preview(
            lore_spine=lore_spine_context,
            upstream={"source": source_bubble_context, "connected": connected_bubble_context},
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
            context_preview=context_preview,
            key_prefix="door_identity_",
        )

with open_tab:
    if current_door.status != "open":
        st.info("These fields are only available for open doors.")
    else:
        st.markdown("### Open Status Fields")
        st.caption("Details about the active connection between Bubbles.")

        for field_schema in DOOR_OPEN_FIELDS:
            field_name = field_schema["name"]
            existing = existing_fields.get(field_name)

            # Build context preview
            completed_fields = {
                f.field_name: f.content
                for f in current_door.fields
                if f.content and f.field_order < field_schema["order"]
            }

            context_preview = context_builder.format_context_preview(
                lore_spine=lore_spine_context,
                upstream={"source": source_bubble_context, "connected": connected_bubble_context},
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
                context_preview=context_preview,
                key_prefix="door_open_",
            )

        # Bulk generation
        st.markdown("---")
        remaining = [
            f["name"] for f in DOOR_OPEN_FIELDS
            if f["name"] not in existing_fields or not existing_fields[f["name"]].content
        ]

        if remaining:
            if st.button(
                f"🚀 Generate All Open Fields ({len(remaining)} fields)",
                use_container_width=True,
            ):
                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, field_name in enumerate(remaining):
                    field_schema = next(f for f in DOOR_OPEN_FIELDS if f["name"] == field_name)

                    status_text.text(f"Generating {field_schema['label']}...")
                    progress_bar.progress((i + 1) / len(remaining))

                    # Build context
                    completed_fields = field_service.get_completed_fields("door", current_door.id)

                    context = {
                        "completed": completed_fields,
                        "lore_spine": lore_spine_context,
                        "source_bubble": source_bubble_context,
                        "connected_bubble": connected_bubble_context,
                        "user_seed": None,
                        "mode": "auto",
                    }

                    prompt = get_door_prompt(field_name, context)
                    system_prompt = get_door_system_prompt()

                    content, error = gen_service.generate_single_field(
                        entity_type="door",
                        entity_id=current_door.id,
                        campaign_id=campaign_id,
                        field_name=field_name,
                        system_prompt=system_prompt,
                    )

                    if error:
                        st.warning(f"Failed: {field_schema['label']}: {error}")

                status_text.text("Complete!")
                st.success("All open fields generated!")
                st.rerun()
        else:
            st.success("✅ All open status fields complete!")


# Export section
st.markdown("---")

# Get bubble names for export
source_bubble_name = "Unknown"
if source_bubble:
    source_name_field = next(
        (f for f in source_bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    source_bubble_name = extract_bubble_name(source_name_field.content) if source_name_field else f"Bubble {source_bubble.id[:8]}"

connected_bubble_name = None
if connected_bubble:
    connected_name_field = next(
        (f for f in connected_bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    connected_bubble_name = extract_bubble_name(connected_name_field.content) if connected_name_field else f"Bubble {connected_bubble.id[:8]}"

# Generate markdown content
export_service = ExportService()
markdown_content = export_service.export_door_markdown(
    door=current_door,
    source_bubble_name=source_bubble_name,
    connected_bubble_name=connected_bubble_name,
)

export_section(
    entity_type="Door",
    entity_name=door_display_name,
    markdown_content=markdown_content,
    key_prefix="door_export",
)


# Navigation
st.markdown("---")
nav_cols = st.columns(2)
with nav_cols[0]:
    if st.button("← Back to Bubbles", use_container_width=True):
        st.switch_page("pages/3_🫧_Bubbles.py")
with nav_cols[1]:
    if st.button("Continue to POIs →", use_container_width=True):
        st.switch_page("pages/5_📍_POIs.py")
