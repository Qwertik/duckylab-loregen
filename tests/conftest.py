"""
Pytest fixtures for Bubble Worlds Generator tests.
"""

import os
import pytest
from unittest.mock import MagicMock, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models.database import Base
from models.campaign import Campaign
from models.lore_spine import LoreSpine, SpineField
from models.bubble import Bubble, BubbleField
from models.door import Door, DoorField
from models.poi import POI, POIField
from models.npc import NPC, NPCField


@pytest.fixture(scope="function")
def test_engine():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def test_session(test_engine):
    """Create a test database session."""
    Session = sessionmaker(bind=test_engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def mock_llm_response():
    """Mock LLM response for testing."""
    return "This is a generated response for testing purposes."


@pytest.fixture
def mock_generation_service(mock_llm_response):
    """Mock GenerationService that returns predictable responses."""
    with patch("services.generation_service.GenerationService") as mock:
        instance = mock.return_value
        instance.generate_single_field.return_value = (mock_llm_response, None)
        instance.generate_content.return_value = mock_llm_response
        yield instance


@pytest.fixture
def sample_campaign(test_session) -> Campaign:
    """Create a sample campaign for testing."""
    campaign = Campaign(
        name="Test Campaign",
        description="A test campaign for unit tests",
    )
    test_session.add(campaign)
    test_session.commit()

    # Create associated lore spine
    lore_spine = LoreSpine(campaign_id=campaign.id)
    test_session.add(lore_spine)
    test_session.commit()

    return campaign


@pytest.fixture
def sample_lore_spine(test_session, sample_campaign) -> LoreSpine:
    """Get the lore spine for the sample campaign."""
    lore_spine = test_session.query(LoreSpine).filter_by(
        campaign_id=sample_campaign.id
    ).first()

    # Add some completed fields
    fields = [
        SpineField(
            lore_spine_id=lore_spine.id,
            field_name="convergence",
            field_order=0,
            content="The worlds collided in a flash of blinding light.",
            input_mode="auto",
        ),
        SpineField(
            lore_spine_id=lore_spine.id,
            field_name="time_since",
            field_order=1,
            content="Three generations have passed since the Convergence.",
            input_mode="auto",
        ),
    ]
    test_session.add_all(fields)
    test_session.commit()

    return lore_spine


@pytest.fixture
def sample_bubble(test_session, sample_campaign) -> Bubble:
    """Create a sample bubble for testing."""
    bubble = Bubble(campaign_id=sample_campaign.id)
    test_session.add(bubble)
    test_session.commit()

    # Add some fields
    fields = [
        BubbleField(
            bubble_id=bubble.id,
            field_name="mother_world",
            field_order=0,
            content="A realm of eternal twilight.",
            input_mode="auto",
            layer=1,
        ),
        BubbleField(
            bubble_id=bubble.id,
            field_name="bubble_name",
            field_order=4,
            content="The Twilight Vale",
            input_mode="seed",
            user_input="twilight themed",
            layer=1,
        ),
    ]
    test_session.add_all(fields)
    test_session.commit()

    return bubble


@pytest.fixture
def sample_door(test_session, sample_bubble) -> Door:
    """Create a sample door for testing."""
    door = Door(
        source_bubble_id=sample_bubble.id,
        status="open",
    )
    test_session.add(door)
    test_session.commit()
    return door


@pytest.fixture
def sample_poi(test_session, sample_bubble) -> POI:
    """Create a sample POI for testing."""
    poi = POI(bubble_id=sample_bubble.id)
    test_session.add(poi)
    test_session.commit()
    return poi


@pytest.fixture
def sample_npc(test_session, sample_bubble, sample_poi) -> NPC:
    """Create a sample NPC for testing."""
    npc = NPC(
        bubble_id=sample_bubble.id,
        poi_id=sample_poi.id,
    )
    test_session.add(npc)
    test_session.commit()
    return npc


@pytest.fixture
def context_with_lore_spine(sample_lore_spine):
    """Build a context dict with lore spine data."""
    return {
        "lore_spine": {
            "convergence": "The worlds collided in a flash of blinding light.",
            "time_since": "Three generations have passed since the Convergence.",
        },
        "completed": {},
        "upstream": {},
    }
