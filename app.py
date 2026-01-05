"""
Bubble Worlds Generator - Streamlit Application Entry Point

A D&D campaign world generator using LangGraph and Claude.
"""

import streamlit as st

from config import STREAMLIT_PAGE_TITLE, STREAMLIT_PAGE_ICON, STREAMLIT_LAYOUT
from models.database import init_db


def main():
    """Main application entry point."""

    # Page configuration
    st.set_page_config(
        page_title=STREAMLIT_PAGE_TITLE,
        page_icon=STREAMLIT_PAGE_ICON,
        layout=STREAMLIT_LAYOUT,
        initial_sidebar_state="expanded",
    )

    # Initialize database on first run
    if "db_initialized" not in st.session_state:
        init_db()
        st.session_state.db_initialized = True

    # Main page content
    st.title(f"{STREAMLIT_PAGE_ICON} Bubble Worlds Generator")

    st.markdown("""
    Welcome to the Bubble Worlds Generator! This tool helps you create
    interconnected D&D campaign worlds using AI-assisted generation.

    ## Getting Started

    1. **Create or select a campaign** from the Home page
    2. **Build your Lore Spine** - the foundational lore for your setting
    3. **Create Bubbles** - individual world fragments with their own cultures
    4. **Connect Bubbles with Doors** - portals that link your worlds
    5. **Add POIs and NPCs** - flesh out the details

    ## Navigation

    Use the sidebar to navigate between pages:

    - 🏠 **Home** - Campaign selection and creation
    - 📜 **Lore Spine** - Campaign-wide lore and themes
    - 🫧 **Bubbles** - Individual world fragments
    - 🚪 **Doors** - Connections between bubbles
    - 📍 **POIs** - Points of interest
    - 👤 **NPCs** - Non-player characters
    - 🗺️ **Network** - Visual map of connections
    - 📤 **Export** - Export your campaign
    """)

    # Quick status
    if "current_campaign_id" in st.session_state:
        st.sidebar.success(f"Active Campaign: {st.session_state.get('current_campaign_name', 'Unnamed')}")
    else:
        st.sidebar.info("No campaign selected")
        st.sidebar.markdown("[Go to Home →](./Home)")


if __name__ == "__main__":
    main()
