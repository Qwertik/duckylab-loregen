"""
Home page - Campaign selection and creation.
"""

import streamlit as st

from models.database import init_db
from services.campaign_service import CampaignService


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="Home - Bubble Worlds",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Campaign Selection")

service = CampaignService()

# Get all campaigns
campaigns = service.get_all_campaigns()

# Campaign selection section
if campaigns:
    st.subheader("Your Campaigns")

    for campaign in campaigns:
        with st.container(border=True):
            cols = st.columns([4, 1, 1, 1])

            with cols[0]:
                st.markdown(f"### {campaign.name}")
                if campaign.description:
                    st.caption(campaign.description)
                st.caption(f"📅 Updated: {campaign.updated_at.strftime('%Y-%m-%d %H:%M')}")

            with cols[1]:
                bubble_count = len(campaign.bubbles) if campaign.bubbles else 0
                st.metric("Bubbles", bubble_count)

            with cols[2]:
                if st.button("Open", key=f"open_{campaign.id}", use_container_width=True):
                    st.session_state["current_campaign_id"] = campaign.id
                    st.session_state["current_campaign_name"] = campaign.name
                    st.switch_page("pages/2_📜_Lore_Spine.py")

            with cols[3]:
                if st.button("🗑️", key=f"del_{campaign.id}", help="Delete campaign"):
                    st.session_state["confirm_delete"] = campaign.id

    # Delete confirmation
    if "confirm_delete" in st.session_state:
        campaign_to_delete = st.session_state["confirm_delete"]
        campaign_name = next(
            (c.name for c in campaigns if c.id == campaign_to_delete),
            "Unknown"
        )

        st.warning(f"⚠️ Are you sure you want to delete **{campaign_name}**? This cannot be undone.")

        confirm_cols = st.columns(2)
        with confirm_cols[0]:
            if st.button("Yes, Delete", type="primary", use_container_width=True):
                service.delete_campaign(campaign_to_delete)
                del st.session_state["confirm_delete"]
                st.rerun()
        with confirm_cols[1]:
            if st.button("Cancel", use_container_width=True):
                del st.session_state["confirm_delete"]
                st.rerun()

else:
    st.info("No campaigns yet. Create one below to get started!")

# Divider
st.divider()

# Create new campaign section
st.subheader("Create New Campaign")

with st.form("new_campaign", clear_on_submit=True):
    name = st.text_input(
        "Campaign Name",
        placeholder="e.g., The Shattered Realms",
    )

    description = st.text_area(
        "Description (optional)",
        placeholder="A brief description of your campaign...",
        height=100,
    )

    submitted = st.form_submit_button("Create Campaign", use_container_width=True)

    if submitted:
        if not name:
            st.error("Please enter a campaign name.")
        else:
            campaign = service.create_campaign(name, description)
            st.session_state["current_campaign_id"] = campaign.id
            st.session_state["current_campaign_name"] = campaign.name
            st.success(f"Created campaign: **{name}**")
            st.switch_page("pages/2_📜_Lore_Spine.py")

# Sidebar info
with st.sidebar:
    st.markdown("### Quick Start Guide")
    st.markdown("""
    1. **Create a campaign** with a name
    2. **Define your Lore Spine** - the shared lore
    3. **Create Bubbles** - your world fragments
    4. **Connect with Doors** - portals between worlds
    5. **Add details** - POIs, NPCs, factions
    6. **Export** - when you're ready
    """)
