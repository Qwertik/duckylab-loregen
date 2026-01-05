"""
Generation service for LLM interactions and graph invocation.
"""

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    DEFAULT_MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    LLM_RETRY_ATTEMPTS,
    LLM_RETRY_MIN_WAIT,
    LLM_RETRY_MAX_WAIT,
)
from prompts.system_prompts import SYSTEM_PROMPT


# Lazy initialization of client
_client: OpenAI | None = None


def get_client() -> OpenAI:
    """Get or create the OpenAI-compatible client for FastLLM router."""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
        )
    return _client


@retry(
    stop=stop_after_attempt(LLM_RETRY_ATTEMPTS),
    wait=wait_exponential(min=LLM_RETRY_MIN_WAIT, max=LLM_RETRY_MAX_WAIT),
)
def generate_field(
    prompt: str,
    system_prompt: str | None = None,
    max_tokens: int = MAX_TOKENS,
    temperature: float = TEMPERATURE,
) -> str:
    """
    Generate content for a single field using LLM via FastLLM router.

    Args:
        prompt: The user prompt with context and field requirements
        system_prompt: Optional system prompt (defaults to SYSTEM_PROMPT)
        max_tokens: Maximum tokens in response
        temperature: Sampling temperature

    Returns:
        Generated content string

    Raises:
        Exception: If generation fails after retries
    """
    client = get_client()

    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt or SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content


def generate_field_safe(
    prompt: str,
    system_prompt: str | None = None,
    max_tokens: int = MAX_TOKENS,
    temperature: float = TEMPERATURE,
) -> tuple[str | None, str | None]:
    """
    Generate content with error handling.

    Returns:
        Tuple of (content, error_message). One will be None.
    """
    try:
        content = generate_field(prompt, system_prompt, max_tokens, temperature)
        return content, None
    except Exception as e:
        return None, str(e)


class GenerationService:
    """
    Service for managing generation operations.

    Provides high-level methods for generating entity fields
    using LangGraph workflows.
    """

    def __init__(self):
        from services.context_builder import ContextBuilder
        from services.field_service import FieldService
        from graphs.base_graph import GenerationGraphFactory

        self.context_builder = ContextBuilder()
        self.field_service = FieldService()
        self._graph_factory: GenerationGraphFactory | None = None

    @property
    def graph_factory(self) -> "GenerationGraphFactory":
        """Lazy initialization of graph factory."""
        if self._graph_factory is None:
            from graphs.base_graph import GenerationGraphFactory

            self._graph_factory = GenerationGraphFactory(
                generate_fn=generate_field,
                context_builder=self.context_builder,
                save_field_fn=self._save_field_wrapper,
            )
        return self._graph_factory

    def _save_field_wrapper(
        self,
        entity_type: str,
        entity_id: str,
        field_name: str,
        content: str,
        user_input: str | None,
        input_mode: str,
    ) -> None:
        """Wrapper for field_service.save_field."""
        self.field_service.save_field(
            entity_type=entity_type,
            entity_id=entity_id,
            field_name=field_name,
            content=content,
            user_input=user_input,
            input_mode=input_mode,
        )

    def generate_single_field(
        self,
        entity_type: str,
        entity_id: str,
        campaign_id: str,
        field_name: str,
        user_input: str | None = None,
        system_prompt: str | None = None,
    ) -> tuple[str | None, str | None]:
        """
        Generate a single field for an entity.

        Args:
            entity_type: Type of entity
            entity_id: Entity UUID
            campaign_id: Campaign UUID
            field_name: Field to generate
            user_input: Optional user input
            system_prompt: Optional custom system prompt

        Returns:
            Tuple of (content, error_message)
        """
        from schemas.field_schemas import get_field_schema

        # Get existing completed fields for context
        completed_fields = self.field_service.get_completed_fields(
            entity_type, entity_id
        )

        # Build context
        context = self.context_builder.build_full_context(
            entity_type=entity_type,
            entity_id=entity_id,
            campaign_id=campaign_id,
            completed_fields=completed_fields,
        )

        # Get field schema
        field_schema = get_field_schema(entity_type, field_name)
        if not field_schema:
            return None, f"Unknown field: {field_name}"

        # Build prompt
        prompt = self._build_field_prompt(
            field_schema=field_schema,
            context=context,
            user_input=user_input,
        )

        # Generate
        content, error = generate_field_safe(prompt, system_prompt)

        if content:
            # Determine input mode
            from graphs.base_graph import determine_input_mode
            input_mode = determine_input_mode(user_input)

            # Save to database
            self.field_service.save_field(
                entity_type=entity_type,
                entity_id=entity_id,
                field_name=field_name,
                content=content,
                user_input=user_input,
                input_mode=input_mode,
            )

        return content, error

    def _build_field_prompt(
        self,
        field_schema: dict,
        context: dict,
        user_input: str | None,
    ) -> str:
        """Build a prompt for generating a field."""
        parts = []

        # Add context
        context_str = self.context_builder.format_context_for_prompt(context)
        if context_str:
            parts.append(context_str)

        # Add field task
        parts.append(f"\n## Your Task")
        parts.append(f"Generate content for: **{field_schema['label']}**")
        parts.append(f"Description: {field_schema['description']}")

        # Add user input if provided
        if user_input:
            word_count = len(user_input.split())
            if word_count < 20:
                parts.append(f"\n## User Seeds (incorporate these)")
                parts.append(f'The user provided these seeds/keywords: "{user_input}"')
                parts.append("Expand on these seeds while maintaining consistency.")
            else:
                parts.append(f"\n## User Input (refine/enhance this)")
                parts.append(f"The user provided:\n{user_input}")
                parts.append("Refine and enhance this content while preserving the user's intent.")

        # Output guidance
        parts.append(f"\n## Output")
        parts.append("Provide the content for this field only. Be detailed but focused.")
        parts.append("Do not include the field label or any meta-commentary.")

        return "\n".join(parts)

    def generate_all_remaining(
        self,
        entity_type: str,
        entity_id: str,
        campaign_id: str,
        parent_id: str | None = None,
        user_inputs: dict[str, str | None] | None = None,
        system_prompt: str | None = None,
    ) -> dict[str, str]:
        """
        Generate all remaining fields for an entity.

        Args:
            entity_type: Type of entity
            entity_id: Entity UUID
            campaign_id: Campaign UUID
            parent_id: Optional parent entity ID
            user_inputs: Dict of field_name -> user_input
            system_prompt: Optional custom system prompt

        Returns:
            Dict of field_name -> generated content
        """
        from schemas.field_schemas import get_field_sequence

        # Get field sequence
        field_sequence = get_field_sequence(entity_type)

        # Get existing fields
        existing_fields = self.field_service.get_completed_fields(
            entity_type, entity_id
        )
        locked_fields = self.field_service.get_locked_fields(
            entity_type, entity_id
        )

        # Find remaining fields
        remaining = [
            f for f in field_sequence
            if f not in existing_fields and f not in locked_fields
        ]

        if not remaining:
            return existing_fields

        # Generate each remaining field
        user_inputs = user_inputs or {}
        results = dict(existing_fields)

        for field_name in remaining:
            content, error = self.generate_single_field(
                entity_type=entity_type,
                entity_id=entity_id,
                campaign_id=campaign_id,
                field_name=field_name,
                user_input=user_inputs.get(field_name),
                system_prompt=system_prompt,
            )

            if content:
                results[field_name] = content
            elif error:
                # Log error but continue
                print(f"Error generating {field_name}: {error}")

        return results
