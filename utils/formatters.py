"""
Formatting utilities for display and extraction.
"""

import re


def extract_bubble_name(content: str) -> str:
    """Extract the actual bubble name from generated content.

    Handles cases where LLM generates prose like:
    'The inhabitants refer to their home as Orizon, the Last Ticking Heart.'

    Returns the extracted name, max 50 characters.
    """
    if not content:
        return ""

    # Strip markdown formatting (bold, italic, strikethrough, code)
    content = re.sub(r'\*\*|\*|__|~~|`', '', content)

    # First, check if the first line is already just a name (1-5 words, no common prose starters)
    first_line = content.split("\n")[0].strip()
    prose_starters = ["the ", "this ", "inhabitants ", "people ", "locals ", "citizens "]
    if len(first_line.split()) <= 5 and not any(first_line.lower().startswith(s) for s in prose_starters):
        return first_line[:50]

    # Try to extract name from common patterns
    # Note: Don't use IGNORECASE - we want to capture proper nouns starting with capitals
    patterns = [
        # "designated as X" or "officially X" - highest priority for formal names
        r'(?:officially )?designated as\s+([A-Z][A-Za-z\-\' ]+?)(?:,|\.|\s+though|\s+but|\s+and|\s*$)',
        # "call their home X" or "call it X" or "refer to...as X" - non-greedy .{0,20}?
        r'(?:refer(?:red)? to .{0,20}?as|call(?:ed)? (?:it|their .{0,15}?))\s+([A-Z][A-Za-z\-\' ]+?)(?:,|\.|\s+a\s|\s+the\s|\s+which|\s+that|\s*$)',
        # "known as X" or "named X" or "called X"
        r'(?:known as|named|called)\s+([A-Z][A-Za-z\-\' ]+?)(?:,|\.|\s+a\s|\s+the\s|\s+which|\s+that|\s*$)',
        # "home is X" or "home as X"
        r'home (?:is |as )([A-Z][A-Za-z\-\' ]+?)(?:,|\.|\s+a\s|\s+the\s|\s+which|\s+that|\s*$)',
    ]

    for pattern in patterns:
        match = re.search(pattern, content)  # No IGNORECASE - proper nouns are capitalized
        if match:
            name = match.group(1).strip()
            # Clean up trailing words like "the" at the end
            name = re.sub(r'\s+the$', '', name, flags=re.IGNORECASE)
            if name:  # Only return if we got something
                return name[:50]

    # Fallback: first line truncated
    return first_line[:50]


def extract_door_name(content: str) -> str:
    """Extract the actual door name from generated content.

    Similar to bubble name extraction but for door names.
    Returns the extracted name, max 50 characters.
    """
    if not content:
        return ""

    # Strip markdown formatting
    content = re.sub(r'\*\*|\*|__|~~|`', '', content)

    # First line check - if it's short and looks like a name
    first_line = content.split("\n")[0].strip()
    prose_starters = ["the ", "this ", "travelers ", "locals ", "it is ", "known "]
    if len(first_line.split()) <= 6 and not any(first_line.lower().startswith(s) for s in prose_starters):
        return first_line[:50]

    # Try to extract from common patterns
    patterns = [
        # "called X" or "known as X" or "named X"
        r'(?:called|known as|named)\s+([A-Z][A-Za-z\-\'\s]+?)(?:,|\.|\s+by|\s+because|\s+for|\s+due|\s*$)',
        # "the X Gate/Door/Portal/Passage"
        r'[Tt]he\s+([A-Z][A-Za-z\-\'\s]+?(?:Gate|Door|Portal|Passage|Arch|Threshold|Crossing))(?:,|\.|\s+is|\s+was|\s*$)',
        # "X" at start of sentence followed by "is" or "was"
        r'^([A-Z][A-Za-z\-\'\s]+?)\s+(?:is|was|connects)',
    ]

    for pattern in patterns:
        match = re.search(pattern, content)
        if match:
            name = match.group(1).strip()
            if name:
                return name[:50]

    # Fallback: first line truncated
    return first_line[:50]


def extract_poi_name(content: str) -> str:
    """Extract the actual POI name from generated content.

    Handles cases where LLM generates prose like:
    'The Suture of the Tenth Gear is a jagged promontory...'

    Returns the extracted name, max 50 characters.
    """
    if not content:
        return ""

    # Strip markdown formatting
    content = re.sub(r'\*\*|\*|__|~~|`', '', content)

    # First line
    first_line = content.split("\n")[0].strip()

    # Check if first line is short enough to be just a name
    prose_starters = ["the ", "this ", "it ", "located ", "found ", "situated "]
    if len(first_line.split()) <= 6 and not any(first_line.lower().startswith(s) for s in prose_starters):
        return first_line[:50]

    # Try to extract name before "is a", "is the", "is an", etc.
    patterns = [
        # "X is a/an/the..." - capture everything before "is a/an/the"
        r'^(.+?)\s+is\s+(?:a|an|the)\s',
        # "called X" or "known as X" or "named X"
        r'(?:called|known as|named)\s+([A-Z][A-Za-z\-\'\s]+?)(?:,|\.|\s+is|\s+was|\s*$)',
        # Just the first few words if they start with capital
        r'^([A-Z][A-Za-z\-\'\s]{2,40}?)(?:,|\s+is\s|\s+was\s|\s+sits\s|\s+stands\s)',
    ]

    for pattern in patterns:
        match = re.search(pattern, first_line)
        if match:
            name = match.group(1).strip()
            if name and len(name) >= 3:
                return name[:50]

    # Fallback: first line truncated
    return first_line[:50]


def get_entity_display_name(fields: list, name_field_key: str, entity_id: str, prefix: str = "") -> str:
    """Get display name for any entity from its fields.

    Args:
        fields: List of field objects with field_name and content attributes
        name_field_key: The field_name to look for (e.g., 'bubble_name', 'poi_name')
        entity_id: Fallback ID to use if no name found
        prefix: Optional prefix for fallback (e.g., 'Bubble', 'POI')

    Returns:
        Display name string
    """
    name_field = next(
        (f for f in fields if f.field_name == name_field_key and f.content),
        None
    )

    if name_field:
        if name_field_key == "bubble_name":
            return extract_bubble_name(name_field.content)
        else:
            # For other entities, just take first line
            return name_field.content.split("\n")[0][:50]

    fallback_prefix = f"{prefix} " if prefix else ""
    return f"{fallback_prefix}{entity_id[:8]}"
