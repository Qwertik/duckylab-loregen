"""
Base LangGraph generation workflow factory.

Provides a unified factory for creating field-by-field generation graphs
for all entity types (LoreSpine, Bubble, Door, POI, NPC).
"""

from typing import TypedDict, Literal, Any, Callable
from langgraph.graph import StateGraph, END

from config import SEED_MODE_WORD_THRESHOLD


class GenerationState(TypedDict):
    """
    State schema for generation graphs.

    This state is passed through all nodes in the generation workflow.
    """

    # Entity identification
    entity_type: str                    # "lore_spine", "bubble", "door", "poi", "npc"
    entity_id: str                      # UUID of the entity
    campaign_id: str                    # UUID of the campaign
    parent_id: str | None               # e.g., bubble_id for POI (if applicable)

    # Field tracking
    field_sequence: list[str]           # Ordered field names to generate
    current_field_index: int            # Current position in sequence
    completed_fields: dict[str, str]    # {field_name: content}
    locked_fields: set[str]             # Fields that shouldn't be regenerated

    # User input
    user_inputs: dict[str, str | None]  # {field_name: input or None}
    input_modes: dict[str, str]         # {field_name: "full" | "seed" | "auto"}

    # Context for LLM
    lore_spine_context: dict            # Campaign-level lore
    upstream_context: dict              # Parent entity fields
    sibling_context: list[dict]         # Related entities

    # Current generation
    current_field: str | None           # Field currently being generated
    current_output: str | None          # Generated content
    validation_errors: list[str]        # Any validation issues

    # Control flow
    generation_complete: bool           # True when all fields done
    needs_subgraph: str | None          # e.g., "stat_block" if monster needs stats
    error_message: str | None           # Error message if generation failed


def determine_input_mode(user_input: str | None) -> str:
    """
    Determine the input mode based on user input.

    - "auto": No user input, fully AI-generated
    - "seed": Short user input to guide generation
    - "full": User provided complete content
    """
    if not user_input or user_input.strip() == "":
        return "auto"

    word_count = len(user_input.split())
    if word_count < SEED_MODE_WORD_THRESHOLD:
        return "seed"
    else:
        return "full"


class GenerationGraphFactory:
    """
    Factory for creating LangGraph generation workflows.

    Creates standardized field-by-field generation graphs that can be
    configured for any entity type.
    """

    def __init__(
        self,
        generate_fn: Callable[[str, str], str],
        context_builder: Any,
        save_field_fn: Callable[[str, str, str, str, str | None, str], None],
    ):
        """
        Initialize the factory.

        Args:
            generate_fn: Function to call LLM (prompt, system_prompt) -> content
            context_builder: ContextBuilder instance for assembling context
            save_field_fn: Function to save field to database
                          (entity_type, entity_id, field_name, content, user_input, input_mode)
        """
        self.generate_fn = generate_fn
        self.context_builder = context_builder
        self.save_field_fn = save_field_fn

    def create(
        self,
        entity_type: str,
        field_sequence: list[str],
        field_prompts: dict[str, Callable[[dict], str]],
        system_prompt: str,
        subgraph_triggers: dict[str, str] | None = None,
    ) -> StateGraph:
        """
        Create a generation graph for an entity type.

        Args:
            entity_type: Type of entity (lore_spine, bubble, etc.)
            field_sequence: Ordered list of field names
            field_prompts: Dict mapping field names to prompt builder functions
            system_prompt: System prompt for LLM
            subgraph_triggers: Optional dict mapping field names to subgraph names

        Returns:
            Compiled StateGraph ready for invocation
        """
        graph = StateGraph(GenerationState)

        # Create node functions with closures over configuration
        def load_context_node(state: GenerationState) -> GenerationState:
            """Load all context needed for generation."""
            context = self.context_builder.build_full_context(
                entity_type=state["entity_type"],
                entity_id=state["entity_id"],
                campaign_id=state["campaign_id"],
                completed_fields=state["completed_fields"],
            )

            state["lore_spine_context"] = context.get("lore_spine", {})
            state["upstream_context"] = context.get("upstream", {})
            state["sibling_context"] = context.get("siblings", [])

            return state

        def get_next_field_node(state: GenerationState) -> GenerationState:
            """Advance to next field in sequence."""
            next_index = state["current_field_index"] + 1

            if next_index >= len(state["field_sequence"]):
                state["generation_complete"] = True
                state["current_field"] = None
            else:
                state["current_field_index"] = next_index
                state["current_field"] = state["field_sequence"][next_index]

            return state

        def check_user_input_node(state: GenerationState) -> GenerationState:
            """Check user input and determine input mode."""
            current_field = state["current_field"]
            user_input = state["user_inputs"].get(current_field)

            mode = determine_input_mode(user_input)
            state["input_modes"][current_field] = mode

            return state

        def use_user_input_node(state: GenerationState) -> GenerationState:
            """Use user input directly as content."""
            current_field = state["current_field"]
            user_input = state["user_inputs"].get(current_field)

            state["current_output"] = user_input
            return state

        def generate_seeded_node(state: GenerationState) -> GenerationState:
            """Generate content using user seed."""
            current_field = state["current_field"]
            user_input = state["user_inputs"].get(current_field)

            # Build prompt with seed
            prompt_builder = field_prompts.get(current_field)
            if prompt_builder:
                prompt = prompt_builder({
                    "lore_spine": state["lore_spine_context"],
                    "upstream": state["upstream_context"],
                    "completed": state["completed_fields"],
                    "user_seed": user_input,
                    "mode": "seed",
                })
            else:
                prompt = self._build_default_prompt(state, user_input, "seed")

            try:
                content = self.generate_fn(prompt, system_prompt)
                state["current_output"] = content
                state["error_message"] = None
            except Exception as e:
                state["error_message"] = str(e)
                state["current_output"] = None

            return state

        def generate_auto_node(state: GenerationState) -> GenerationState:
            """Generate content fully automatically."""
            current_field = state["current_field"]

            # Build prompt
            prompt_builder = field_prompts.get(current_field)
            if prompt_builder:
                prompt = prompt_builder({
                    "lore_spine": state["lore_spine_context"],
                    "upstream": state["upstream_context"],
                    "completed": state["completed_fields"],
                    "user_seed": None,
                    "mode": "auto",
                })
            else:
                prompt = self._build_default_prompt(state, None, "auto")

            try:
                content = self.generate_fn(prompt, system_prompt)
                state["current_output"] = content
                state["error_message"] = None
            except Exception as e:
                state["error_message"] = str(e)
                state["current_output"] = None

            return state

        def validate_output_node(state: GenerationState) -> GenerationState:
            """Validate generated output."""
            state["validation_errors"] = []

            if not state["current_output"]:
                state["validation_errors"].append("No content generated")
            elif len(state["current_output"].strip()) < 10:
                state["validation_errors"].append("Content too short")

            return state

        def store_field_node(state: GenerationState) -> GenerationState:
            """Store completed field to database and state."""
            current_field = state["current_field"]
            content = state["current_output"]

            # Add to completed fields for context
            state["completed_fields"][current_field] = content

            # Persist to database
            self.save_field_fn(
                state["entity_type"],
                state["entity_id"],
                current_field,
                content,
                state["user_inputs"].get(current_field),
                state["input_modes"].get(current_field, "auto"),
            )

            return state

        def check_subgraph_node(state: GenerationState) -> GenerationState:
            """Check if current field triggers a subgraph."""
            current_field = state["current_field"]

            if subgraph_triggers and current_field in subgraph_triggers:
                state["needs_subgraph"] = subgraph_triggers[current_field]
            else:
                state["needs_subgraph"] = None

            return state

        # Add nodes
        graph.add_node("load_context", load_context_node)
        graph.add_node("get_next_field", get_next_field_node)
        graph.add_node("check_user_input", check_user_input_node)
        graph.add_node("use_user_input", use_user_input_node)
        graph.add_node("generate_seeded", generate_seeded_node)
        graph.add_node("generate_auto", generate_auto_node)
        graph.add_node("validate_output", validate_output_node)
        graph.add_node("store_field", store_field_node)
        graph.add_node("check_subgraph", check_subgraph_node)

        # Set entry point
        graph.set_entry_point("load_context")

        # Add edges
        graph.add_edge("load_context", "get_next_field")

        # Conditional: check if generation complete
        def should_continue(state: GenerationState) -> str:
            if state["generation_complete"]:
                return "complete"
            return "continue"

        graph.add_conditional_edges(
            "get_next_field",
            should_continue,
            {"complete": END, "continue": "check_user_input"},
        )

        # Conditional: route by input mode
        def route_by_input_mode(state: GenerationState) -> str:
            current_field = state["current_field"]

            # Skip locked fields
            if current_field in state["locked_fields"]:
                return "skip"

            mode = state["input_modes"].get(current_field, "auto")
            return mode

        graph.add_conditional_edges(
            "check_user_input",
            route_by_input_mode,
            {
                "full": "use_user_input",
                "seed": "generate_seeded",
                "auto": "generate_auto",
                "skip": "get_next_field",
            },
        )

        # All generation paths lead to validation
        graph.add_edge("use_user_input", "validate_output")
        graph.add_edge("generate_seeded", "validate_output")
        graph.add_edge("generate_auto", "validate_output")

        # Conditional: handle validation errors
        def handle_validation(state: GenerationState) -> str:
            if state["validation_errors"] and state["input_modes"].get(state["current_field"]) == "auto":
                # Only retry for auto mode
                return "retry"
            return "store"

        graph.add_conditional_edges(
            "validate_output",
            handle_validation,
            {"retry": "generate_auto", "store": "store_field"},
        )

        graph.add_edge("store_field", "check_subgraph")

        # Conditional: handle subgraphs
        def handle_subgraph(state: GenerationState) -> str:
            if state["needs_subgraph"]:
                return state["needs_subgraph"]
            return "next"

        # For now, all subgraph paths just continue to next field
        # Subgraph integration will be added in Phase 10
        graph.add_conditional_edges(
            "check_subgraph",
            handle_subgraph,
            {
                "stat_block": "get_next_field",  # Placeholder
                "faction_detail": "get_next_field",  # Placeholder
                "next": "get_next_field",
            },
        )

        return graph.compile()

    def _build_default_prompt(
        self,
        state: GenerationState,
        user_input: str | None,
        mode: str,
    ) -> str:
        """Build a default prompt when no specific prompt builder is provided."""
        context_str = self.context_builder.format_context_for_prompt({
            "lore_spine": state["lore_spine_context"],
            "upstream": state["upstream_context"],
            "siblings": state["sibling_context"],
            "completed": state["completed_fields"],
        })

        parts = [context_str]

        parts.append(f"\n## Your Task")
        parts.append(f"Generate content for field: **{state['current_field']}**")

        if user_input and mode == "seed":
            parts.append(f"\n## User Seeds (incorporate these)")
            parts.append(f'The user provided: "{user_input}"')
            parts.append("Expand on these seeds while maintaining consistency.")

        parts.append("\n## Output")
        parts.append("Provide the content for this field only. Be detailed but focused.")

        return "\n".join(parts)

    def create_initial_state(
        self,
        entity_type: str,
        entity_id: str,
        campaign_id: str,
        parent_id: str | None,
        field_sequence: list[str],
        user_inputs: dict[str, str | None],
        completed_fields: dict[str, str] | None = None,
        locked_fields: set[str] | None = None,
        start_from_field: str | None = None,
    ) -> GenerationState:
        """
        Create initial state for a generation run.

        Args:
            entity_type: Type of entity
            entity_id: UUID of entity
            campaign_id: UUID of campaign
            parent_id: Optional parent entity ID
            field_sequence: Ordered list of field names
            user_inputs: User inputs for fields
            completed_fields: Already completed fields (for partial generation)
            locked_fields: Fields to skip
            start_from_field: Optional field to start from

        Returns:
            Initial GenerationState
        """
        # Determine starting index
        start_index = -1  # Will be incremented to 0 on first get_next_field
        if start_from_field and start_from_field in field_sequence:
            start_index = field_sequence.index(start_from_field) - 1

        return GenerationState(
            entity_type=entity_type,
            entity_id=entity_id,
            campaign_id=campaign_id,
            parent_id=parent_id,
            field_sequence=field_sequence,
            current_field_index=start_index,
            completed_fields=completed_fields or {},
            locked_fields=locked_fields or set(),
            user_inputs=user_inputs,
            input_modes={},
            lore_spine_context={},
            upstream_context={},
            sibling_context=[],
            current_field=None,
            current_output=None,
            validation_errors=[],
            generation_complete=False,
            needs_subgraph=None,
            error_message=None,
        )
