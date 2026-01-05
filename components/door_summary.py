"""
Door summary card component.

Displays a compact summary of a Door with connection info.
"""

import streamlit as st
from typing import Optional

from utils.formatters import extract_bubble_name


def door_summary_card(
    door_name: str | None,
    source_bubble_name: str | None,
    connected_bubble_name: str | None,
    status: str,
    completed_fields: int,
    total_fields: int,
    on_select: callable,
    on_delete: callable,
    key: str,
) -> None:
    """
    Render a door summary card.

    Args:
        door_name: Name of the door (or None if not yet generated)
        source_bubble_name: Name of the source bubble
        connected_bubble_name: Name of the connected bubble (or None)
        status: Door status (open, sealed, unknown)
        completed_fields: Number of completed fields
        total_fields: Total number of fields
        on_select: Callback when door is selected
        on_delete: Callback when delete is requested
        key: Unique key for widgets
    """
    # Status icons
    status_icons = {
        "open": "🚪",
        "sealed": "🔒",
        "unknown": "❓",
    }
    status_icon = status_icons.get(status, "🚪")

    display_name = door_name or "Unnamed Door"

    with st.container(border=True):
        cols = st.columns([1, 4, 2, 1])

        with cols[0]:
            st.markdown(f"### {status_icon}")

        with cols[1]:
            st.markdown(f"**{display_name}**")

            # Connection info
            source_name = source_bubble_name or "Unknown"
            if status == "open" and connected_bubble_name:
                st.caption(f"{source_name} ↔ {connected_bubble_name}")
            elif status == "sealed":
                st.caption(f"{source_name} ⛔ (sealed)")
            elif status == "unknown":
                st.caption(f"{source_name} → ???")
            else:
                st.caption(f"From: {source_name}")

        with cols[2]:
            # Progress
            progress = completed_fields / total_fields if total_fields > 0 else 0
            st.progress(progress)
            st.caption(f"{completed_fields}/{total_fields}")

        with cols[3]:
            if st.button("Edit", key=f"{key}_edit"):
                on_select()


def door_connection_display(
    source_bubble: dict,
    connected_bubble: Optional[dict],
    status: str,
) -> None:
    """
    Display a visual representation of the door connection.

    Args:
        source_bubble: Source bubble info dict
        connected_bubble: Connected bubble info dict (None if unknown/sealed)
        status: Door status
    """
    cols = st.columns([2, 1, 2])

    with cols[0]:
        st.markdown("**Source Bubble**")
        if source_bubble.get("bubble_name"):
            source_name = extract_bubble_name(source_bubble['bubble_name'])
            st.markdown(f"### 🫧 {source_name[:30]}")
        else:
            st.markdown("### 🫧 Source")

        if source_bubble.get("mother_world"):
            # Extract first meaningful line from mother_world
            mother = source_bubble['mother_world'].split('\n')[0][:40]
            st.caption(f"From: {mother}...")

    with cols[1]:
        # Connection arrow based on status
        if status == "open":
            st.markdown("### ⟷")
            st.caption("Open")
        elif status == "sealed":
            st.markdown("### ⛔")
            st.caption("Sealed")
        else:
            st.markdown("### →❓")
            st.caption("Unknown")

    with cols[2]:
        st.markdown("**Connected Bubble**")
        if connected_bubble:
            if connected_bubble.get("bubble_name"):
                connected_name = extract_bubble_name(connected_bubble['bubble_name'])
                st.markdown(f"### 🫧 {connected_name[:30]}")
            else:
                st.markdown("### 🫧 Connected")

            if connected_bubble.get("mother_world"):
                # Extract first meaningful line from mother_world
                mother = connected_bubble['mother_world'].split('\n')[0][:40]
                st.caption(f"From: {mother}...")
        else:
            if status == "sealed":
                st.markdown("### 🔒")
                st.caption("Destination sealed")
            else:
                st.markdown("### ❓")
                st.caption("Destination unknown")


def door_quick_stats(
    exports: str | None,
    imports: str | None,
    traffic_level: str | None,
    controller: str | None,
) -> None:
    """
    Display quick stats about a door's activity.

    Args:
        exports: Exports through this door
        imports: Imports through this door
        traffic_level: Traffic level description
        controller: Who controls the door
    """
    cols = st.columns(4)

    with cols[0]:
        st.markdown("**📤 Exports**")
        if exports:
            st.caption(exports[:80] + "..." if len(exports) > 80 else exports)
        else:
            st.caption("Not defined")

    with cols[1]:
        st.markdown("**📥 Imports**")
        if imports:
            st.caption(imports[:80] + "..." if len(imports) > 80 else imports)
        else:
            st.caption("Not defined")

    with cols[2]:
        st.markdown("**🚶 Traffic**")
        if traffic_level:
            st.caption(traffic_level[:80] + "..." if len(traffic_level) > 80 else traffic_level)
        else:
            st.caption("Not defined")

    with cols[3]:
        st.markdown("**👑 Controller**")
        if controller:
            st.caption(controller[:80] + "..." if len(controller) > 80 else controller)
        else:
            st.caption("Not defined")
