"""
Reusable field editor component for Streamlit.

Provides a consistent UI for editing any field type with:
- User input area
- Generate/regenerate controls
- Lock/unlock functionality
- Content display and editing
- Context preview
"""

import streamlit as st
from typing import Callable, Optional


def field_editor(
    field_name: str,
    field_label: str,
    field_description: str,
    current_content: str | None,
    user_input: str | None,
    is_locked: bool,
    on_generate: Callable[[str, str | None], None],
    on_lock: Callable[[str, bool], None],
    on_edit: Callable[[str, str], None],
    context_preview: str | None = None,
    key_prefix: str = "",
) -> None:
    """
    Render a field editor component.

    Args:
        field_name: Internal field name
        field_label: Display label
        field_description: Help text
        current_content: Currently generated content
        user_input: Original user input (if any)
        is_locked: Whether field is locked
        on_generate: Callback for generation (field_name, user_input)
        on_lock: Callback for lock toggle (field_name, locked)
        on_edit: Callback for content edit (field_name, new_content)
        context_preview: Optional context preview text
        key_prefix: Prefix for widget keys to avoid conflicts
    """
    key_base = f"{key_prefix}{field_name}"

    with st.container(border=True):
        # Header row
        header_cols = st.columns([6, 1, 1, 1])

        with header_cols[0]:
            st.markdown(f"**{field_label}**")

        with header_cols[1]:
            # Lock button
            lock_icon = "🔒" if is_locked else "🔓"
            lock_help = "Unlock field" if is_locked else "Lock field (prevent regeneration)"
            if st.button(lock_icon, key=f"{key_base}_lock", help=lock_help):
                on_lock(field_name, not is_locked)

        with header_cols[2]:
            # Edit button
            edit_help = "Edit content manually"
            if st.button("✏️", key=f"{key_base}_edit_btn", help=edit_help, disabled=not current_content):
                st.session_state[f"{key_base}_editing"] = True

        with header_cols[3]:
            # Regenerate button
            regen_help = "Regenerate this field"
            if st.button("🔄", key=f"{key_base}_regen", help=regen_help, disabled=is_locked):
                # Get current user input from text area
                current_user_input = st.session_state.get(f"{key_base}_input", "")
                on_generate(field_name, current_user_input if current_user_input else None)

        # Context preview expander
        if context_preview:
            with st.expander("View Context Used", expanded=False):
                st.caption(context_preview)

        # Description
        st.caption(field_description)

        # User input area
        input_value = st.text_area(
            "Your input (optional - leave blank for auto-generation)",
            value=user_input or "",
            key=f"{key_base}_input",
            height=80,
            disabled=is_locked,
            label_visibility="collapsed",
            placeholder="Enter seeds/keywords or leave blank for AI generation...",
        )

        # Generate button row
        gen_cols = st.columns([2, 2, 2])
        with gen_cols[0]:
            if st.button(
                "Generate",
                key=f"{key_base}_gen",
                disabled=is_locked,
                use_container_width=True,
            ):
                on_generate(field_name, input_value if input_value else None)

        # Content display/editing
        if current_content:
            st.divider()

            if st.session_state.get(f"{key_base}_editing"):
                # Editing mode
                edited_content = st.text_area(
                    "Edit content",
                    value=current_content,
                    key=f"{key_base}_edited",
                    height=300,
                )

                edit_cols = st.columns(2)
                with edit_cols[0]:
                    if st.button("Save Edit", key=f"{key_base}_save", use_container_width=True):
                        on_edit(field_name, edited_content)
                        st.session_state[f"{key_base}_editing"] = False
                        st.rerun()
                with edit_cols[1]:
                    if st.button("Cancel", key=f"{key_base}_cancel", use_container_width=True):
                        st.session_state[f"{key_base}_editing"] = False
                        st.rerun()
            else:
                # Display mode
                st.markdown("**Generated:**")
                st.markdown(current_content)

                # Status indicator
                status_parts = []
                if is_locked:
                    status_parts.append("🔒 Locked")
                if user_input:
                    status_parts.append("📝 User-seeded")
                else:
                    status_parts.append("🤖 Auto-generated")

                st.caption(" | ".join(status_parts))


def field_editor_compact(
    field_name: str,
    field_label: str,
    current_content: str | None,
    is_locked: bool,
    on_generate: Callable[[str], None],
    on_view: Callable[[str], None],
    key_prefix: str = "",
) -> None:
    """
    Render a compact field editor for list views.

    Shows field status and quick actions without full editing UI.
    """
    key_base = f"{key_prefix}{field_name}"

    cols = st.columns([4, 1, 1, 1])

    with cols[0]:
        # Status indicator
        if current_content:
            status = "✅" if not is_locked else "🔒"
        else:
            status = "⬜"
        st.markdown(f"{status} **{field_label}**")

    with cols[1]:
        if current_content:
            if st.button("👁️", key=f"{key_base}_view", help="View content"):
                on_view(field_name)

    with cols[2]:
        if st.button("🔄", key=f"{key_base}_gen_compact", help="Generate", disabled=is_locked):
            on_generate(field_name)

    with cols[3]:
        if current_content:
            preview = current_content[:50] + "..." if len(current_content) > 50 else current_content
            st.caption(preview)


def field_progress_bar(
    completed: int,
    total: int,
    label: str = "Progress",
) -> None:
    """Display a progress bar for field completion."""
    if total == 0:
        return

    progress = completed / total
    st.progress(progress, text=f"{label}: {completed}/{total} ({progress:.0%})")


def layer_tab_header(
    layer_num: int,
    layer_name: str,
    completed: int,
    total: int,
) -> None:
    """Display a layer tab header with completion status."""
    cols = st.columns([3, 1])

    with cols[0]:
        st.subheader(f"Layer {layer_num}: {layer_name}")

    with cols[1]:
        if total > 0:
            progress = completed / total
            color = "green" if progress == 1 else ("orange" if progress > 0.5 else "red")
            st.markdown(f":{color}[{completed}/{total}]")
