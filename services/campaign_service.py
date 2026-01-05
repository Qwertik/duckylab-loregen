"""
Campaign service for entity CRUD operations.

Provides operations for creating and managing:
- Campaigns
- Lore Spines
- Bubbles
- Doors
- POIs
- NPCs
- Factions
"""

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import joinedload

from models.database import get_session
from models.base import generate_uuid
from models.campaign import Campaign
from models.lore_spine import LoreSpine
from models.bubble import Bubble
from models.door import Door
from models.faction import Faction
from models.poi import POI
from models.npc import NPC


class CampaignService:
    """
    Service for campaign and entity management.
    """

    # =========================================================================
    # Campaign Operations
    # =========================================================================

    def create_campaign(
        self,
        name: str,
        description: str | None = None,
    ) -> Campaign:
        """
        Create a new campaign with an empty lore spine.

        Returns:
            The created Campaign
        """
        with get_session() as session:
            campaign = Campaign(
                id=generate_uuid(),
                name=name,
                description=description,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(campaign)
            session.flush()

            # Create empty lore spine
            spine = LoreSpine(
                id=generate_uuid(),
                campaign_id=campaign.id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(spine)

            # Refresh to get relationships
            session.refresh(campaign)
            return campaign

    def get_campaign(self, campaign_id: str) -> Campaign | None:
        """Get a campaign by ID."""
        with get_session() as session:
            return session.query(Campaign).filter_by(id=campaign_id).first()

    def get_all_campaigns(self) -> list[Campaign]:
        """Get all campaigns, ordered by updated_at descending."""
        with get_session() as session:
            return session.query(Campaign).options(
                joinedload(Campaign.bubbles)
            ).order_by(
                Campaign.updated_at.desc()
            ).all()

    def update_campaign(
        self,
        campaign_id: str,
        name: str | None = None,
        description: str | None = None,
    ) -> Campaign | None:
        """Update a campaign."""
        with get_session() as session:
            campaign = session.query(Campaign).filter_by(id=campaign_id).first()
            if not campaign:
                return None

            if name is not None:
                campaign.name = name
            if description is not None:
                campaign.description = description
            campaign.updated_at = datetime.utcnow()

            session.refresh(campaign)
            return campaign

    def delete_campaign(self, campaign_id: str) -> bool:
        """Delete a campaign and all related entities."""
        with get_session() as session:
            campaign = session.query(Campaign).filter_by(id=campaign_id).first()
            if not campaign:
                return False

            session.delete(campaign)
            return True

    # =========================================================================
    # Lore Spine Operations
    # =========================================================================

    def get_lore_spine(self, campaign_id: str) -> LoreSpine | None:
        """Get the lore spine for a campaign."""
        with get_session() as session:
            return session.query(LoreSpine).options(
                joinedload(LoreSpine.fields)
            ).filter_by(
                campaign_id=campaign_id
            ).first()

    # =========================================================================
    # Bubble Operations
    # =========================================================================

    def create_bubble(
        self,
        campaign_id: str,
        name: str = "New Bubble",
    ) -> Bubble:
        """Create a new bubble."""
        with get_session() as session:
            bubble = Bubble(
                id=generate_uuid(),
                campaign_id=campaign_id,
                name=name,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(bubble)
            session.flush()
            return bubble

    def get_bubble(self, bubble_id: str) -> Bubble | None:
        """Get a bubble by ID."""
        with get_session() as session:
            return session.query(Bubble).options(
                joinedload(Bubble.fields)
            ).filter_by(id=bubble_id).first()

    def get_all_bubbles(self, campaign_id: str) -> list[Bubble]:
        """Get all bubbles for a campaign."""
        with get_session() as session:
            return session.query(Bubble).options(
                joinedload(Bubble.fields)
            ).filter_by(
                campaign_id=campaign_id
            ).order_by(Bubble.created_at).all()

    def update_bubble(
        self,
        bubble_id: str,
        name: str | None = None,
    ) -> Bubble | None:
        """Update a bubble."""
        with get_session() as session:
            bubble = session.query(Bubble).filter_by(id=bubble_id).first()
            if not bubble:
                return None

            if name is not None:
                bubble.name = name
            bubble.updated_at = datetime.utcnow()

            session.refresh(bubble)
            return bubble

    def delete_bubble(self, bubble_id: str) -> bool:
        """Delete a bubble and all related entities."""
        with get_session() as session:
            bubble = session.query(Bubble).filter_by(id=bubble_id).first()
            if not bubble:
                return False

            session.delete(bubble)
            return True

    # =========================================================================
    # Door Operations
    # =========================================================================

    def create_door(
        self,
        bubble_id: str,
        name: str,
        status: str = "open",
        connected_bubble_id: str | None = None,
        relation_status: str | None = None,
    ) -> Door:
        """Create a new door."""
        with get_session() as session:
            door = Door(
                id=generate_uuid(),
                bubble_id=bubble_id,
                connected_bubble_id=connected_bubble_id,
                name=name,
                status=status,
                relation_status=relation_status,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(door)
            session.flush()
            return door

    def get_door(self, door_id: str) -> Door | None:
        """Get a door by ID."""
        with get_session() as session:
            return session.query(Door).options(
                joinedload(Door.fields),
                joinedload(Door.connected_bubble)
            ).filter_by(id=door_id).first()

    def get_bubble_doors(self, bubble_id: str) -> list[Door]:
        """Get all doors originating from a bubble."""
        with get_session() as session:
            return session.query(Door).options(
                joinedload(Door.fields),
                joinedload(Door.connected_bubble)
            ).filter_by(
                bubble_id=bubble_id
            ).order_by(Door.created_at).all()

    def get_door_network(self, campaign_id: str) -> dict:
        """Get all doors and bubbles for a campaign's network view."""
        with get_session() as session:
            bubbles = session.query(Bubble).filter_by(
                campaign_id=campaign_id
            ).all()

            bubble_ids = [b.id for b in bubbles]
            doors = session.query(Door).filter(
                Door.bubble_id.in_(bubble_ids)
            ).all()

            return {
                "bubbles": bubbles,
                "doors": doors,
            }

    def update_door(
        self,
        door_id: str,
        name: str | None = None,
        status: str | None = None,
        connected_bubble_id: str | None = None,
        relation_status: str | None = None,
    ) -> Door | None:
        """Update a door."""
        with get_session() as session:
            door = session.query(Door).filter_by(id=door_id).first()
            if not door:
                return None

            if name is not None:
                door.name = name
            if status is not None:
                door.status = status
            if connected_bubble_id is not None:
                door.connected_bubble_id = connected_bubble_id
            if relation_status is not None:
                door.relation_status = relation_status
            door.updated_at = datetime.utcnow()

            session.refresh(door)
            return door

    def delete_door(self, door_id: str) -> bool:
        """Delete a door."""
        with get_session() as session:
            door = session.query(Door).filter_by(id=door_id).first()
            if not door:
                return False

            session.delete(door)
            return True

    # =========================================================================
    # POI Operations
    # =========================================================================

    def create_poi(
        self,
        bubble_id: str,
        name: str = "New Location",
        poi_type: str = "landmark",
    ) -> POI:
        """Create a new POI."""
        with get_session() as session:
            poi = POI(
                id=generate_uuid(),
                bubble_id=bubble_id,
                name=name,
                poi_type=poi_type,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(poi)
            session.flush()
            return poi

    def get_poi(self, poi_id: str) -> POI | None:
        """Get a POI by ID."""
        with get_session() as session:
            return session.query(POI).options(
                joinedload(POI.fields)
            ).filter_by(id=poi_id).first()

    def get_bubble_pois(self, bubble_id: str) -> list[POI]:
        """Get all POIs for a bubble."""
        with get_session() as session:
            return session.query(POI).options(
                joinedload(POI.fields)
            ).filter_by(
                bubble_id=bubble_id
            ).order_by(POI.created_at).all()

    def update_poi(
        self,
        poi_id: str,
        name: str | None = None,
        poi_type: str | None = None,
    ) -> POI | None:
        """Update a POI."""
        with get_session() as session:
            poi = session.query(POI).filter_by(id=poi_id).first()
            if not poi:
                return None

            if name is not None:
                poi.name = name
            if poi_type is not None:
                poi.poi_type = poi_type
            poi.updated_at = datetime.utcnow()

            session.refresh(poi)
            return poi

    def delete_poi(self, poi_id: str) -> bool:
        """Delete a POI."""
        with get_session() as session:
            poi = session.query(POI).filter_by(id=poi_id).first()
            if not poi:
                return False

            session.delete(poi)
            return True

    # =========================================================================
    # NPC Operations
    # =========================================================================

    def create_npc(
        self,
        bubble_id: str,
        name: str = "New NPC",
        poi_id: str | None = None,
        faction_id: str | None = None,
    ) -> NPC:
        """Create a new NPC."""
        with get_session() as session:
            npc = NPC(
                id=generate_uuid(),
                bubble_id=bubble_id,
                name=name,
                poi_id=poi_id,
                faction_id=faction_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(npc)
            session.flush()
            return npc

    def get_npc(self, npc_id: str) -> NPC | None:
        """Get an NPC by ID."""
        with get_session() as session:
            return session.query(NPC).options(
                joinedload(NPC.fields)
            ).filter_by(id=npc_id).first()

    def get_bubble_npcs(self, bubble_id: str) -> list[NPC]:
        """Get all NPCs for a bubble."""
        with get_session() as session:
            return session.query(NPC).options(
                joinedload(NPC.fields)
            ).filter_by(
                bubble_id=bubble_id
            ).order_by(NPC.created_at).all()

    def get_poi_npcs(self, poi_id: str) -> list[NPC]:
        """Get all NPCs at a POI."""
        with get_session() as session:
            return session.query(NPC).options(
                joinedload(NPC.fields)
            ).filter_by(
                poi_id=poi_id
            ).order_by(NPC.created_at).all()

    def get_faction_npcs(self, faction_id: str) -> list[NPC]:
        """Get all NPCs in a faction."""
        with get_session() as session:
            return session.query(NPC).options(
                joinedload(NPC.fields)
            ).filter_by(
                faction_id=faction_id
            ).order_by(NPC.created_at).all()

    def update_npc(
        self,
        npc_id: str,
        name: str | None = None,
        poi_id: str | None = None,
        faction_id: str | None = None,
    ) -> NPC | None:
        """Update an NPC."""
        with get_session() as session:
            npc = session.query(NPC).filter_by(id=npc_id).first()
            if not npc:
                return None

            if name is not None:
                npc.name = name
            if poi_id is not None:
                npc.poi_id = poi_id
            if faction_id is not None:
                npc.faction_id = faction_id
            npc.updated_at = datetime.utcnow()

            session.refresh(npc)
            return npc

    def delete_npc(self, npc_id: str) -> bool:
        """Delete an NPC."""
        with get_session() as session:
            npc = session.query(NPC).filter_by(id=npc_id).first()
            if not npc:
                return False

            session.delete(npc)
            return True

    # =========================================================================
    # Faction Operations
    # =========================================================================

    def create_faction(
        self,
        bubble_id: str,
        name: str = "New Faction",
        faction_type: str = "authority",
    ) -> Faction:
        """Create a new faction."""
        with get_session() as session:
            faction = Faction(
                id=generate_uuid(),
                bubble_id=bubble_id,
                name=name,
                faction_type=faction_type,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(faction)
            session.flush()
            return faction

    def get_faction(self, faction_id: str) -> Faction | None:
        """Get a faction by ID."""
        with get_session() as session:
            return session.query(Faction).options(
                joinedload(Faction.fields)
            ).filter_by(id=faction_id).first()

    def get_bubble_factions(self, bubble_id: str) -> list[Faction]:
        """Get all factions for a bubble."""
        with get_session() as session:
            return session.query(Faction).options(
                joinedload(Faction.fields)
            ).filter_by(
                bubble_id=bubble_id
            ).order_by(Faction.created_at).all()

    def update_faction(
        self,
        faction_id: str,
        name: str | None = None,
        faction_type: str | None = None,
    ) -> Faction | None:
        """Update a faction."""
        with get_session() as session:
            faction = session.query(Faction).filter_by(id=faction_id).first()
            if not faction:
                return None

            if name is not None:
                faction.name = name
            if faction_type is not None:
                faction.faction_type = faction_type
            faction.updated_at = datetime.utcnow()

            session.refresh(faction)
            return faction

    def delete_faction(self, faction_id: str) -> bool:
        """Delete a faction."""
        with get_session() as session:
            faction = session.query(Faction).filter_by(id=faction_id).first()
            if not faction:
                return False

            session.delete(faction)
            return True

    # =========================================================================
    # Image Operations
    # =========================================================================

    def update_bubble_image(
        self,
        bubble_id: str,
        image_path: str | None,
        image_prompt: str | None,
    ) -> Bubble | None:
        """Update image fields for a bubble."""
        with get_session() as session:
            bubble = session.query(Bubble).filter_by(id=bubble_id).first()
            if not bubble:
                return None

            bubble.image_path = image_path
            bubble.image_prompt = image_prompt
            bubble.image_generated_at = datetime.utcnow() if image_path else None
            bubble.updated_at = datetime.utcnow()

            session.flush()
            return bubble

    def update_poi_image(
        self,
        poi_id: str,
        image_path: str | None,
        image_prompt: str | None,
    ) -> POI | None:
        """Update image fields for a POI."""
        with get_session() as session:
            poi = session.query(POI).filter_by(id=poi_id).first()
            if not poi:
                return None

            poi.image_path = image_path
            poi.image_prompt = image_prompt
            poi.image_generated_at = datetime.utcnow() if image_path else None
            poi.updated_at = datetime.utcnow()

            session.flush()
            return poi

    def update_npc_image(
        self,
        npc_id: str,
        image_path: str | None,
        image_prompt: str | None,
    ) -> NPC | None:
        """Update image fields for an NPC."""
        with get_session() as session:
            npc = session.query(NPC).filter_by(id=npc_id).first()
            if not npc:
                return None

            npc.image_path = image_path
            npc.image_prompt = image_prompt
            npc.image_generated_at = datetime.utcnow() if image_path else None
            npc.updated_at = datetime.utcnow()

            session.flush()
            return npc
