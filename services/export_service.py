"""
Export service for generating Markdown and PDF exports of entities.
"""

import io
from typing import Optional

import markdown
from weasyprint import HTML, CSS

from schemas.field_schemas import (
    LORE_SPINE_FIELDS,
    BUBBLE_FIELDS,
    DOOR_IDENTITY_FIELDS,
    DOOR_OPEN_FIELDS,
    DOOR_SEALED_FIELDS,
    DOOR_UNKNOWN_FIELDS,
    POI_FIELDS,
    NPC_FIELDS,
    LAYER_NAMES,
    get_bubble_fields_by_layer,
)
from utils.formatters import extract_bubble_name, extract_door_name


# CSS for PDF rendering
PDF_CSS = """
@page {
    size: A4;
    margin: 2cm;
}

body {
    font-family: Georgia, serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
}

h1 {
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 0.3em;
    font-size: 24pt;
}

h2 {
    color: #34495e;
    border-bottom: 1px solid #bdc3c7;
    padding-bottom: 0.2em;
    margin-top: 1.5em;
    font-size: 16pt;
}

h3 {
    color: #7f8c8d;
    margin-top: 1em;
    font-size: 12pt;
}

hr {
    border: none;
    border-top: 1px solid #ecf0f1;
    margin: 2em 0;
}

ul {
    margin-left: 1.5em;
}

li {
    margin-bottom: 0.3em;
}

.connected-resources {
    background: #f8f9fa;
    padding: 1em;
    border-radius: 4px;
    margin-top: 2em;
}

table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
}

th, td {
    border: 1px solid #ddd;
    padding: 8px;
    text-align: left;
}

th {
    background-color: #f2f2f2;
}
"""


class ExportService:
    """Service for exporting entities to Markdown and PDF."""

    def _get_field_content(self, fields: list, field_name: str) -> str | None:
        """Get content for a specific field from a list of field objects."""
        for field in fields:
            if field.field_name == field_name and field.content:
                return field.content
        return None

    def _get_field_label(self, schema_list: list, field_name: str) -> str:
        """Get the label for a field from its schema."""
        for schema in schema_list:
            if schema["name"] == field_name:
                return schema["label"]
        return field_name.replace("_", " ").title()

    # =========================================================================
    # Lore Spine Export
    # =========================================================================

    def export_lore_spine_markdown(
        self,
        lore_spine,
        campaign_name: str,
        bubble_names: list[str],
    ) -> str:
        """
        Export a Lore Spine to Markdown.

        Args:
            lore_spine: LoreSpine entity with fields
            campaign_name: Name of the campaign
            bubble_names: List of bubble names in the campaign

        Returns:
            Markdown string
        """
        lines = [f"# Lore Spine: {campaign_name}", ""]

        # Add each field
        for schema in LORE_SPINE_FIELDS:
            content = self._get_field_content(lore_spine.fields, schema["name"])
            if content:
                lines.append(f"## {schema['label']}")
                lines.append("")
                lines.append(content)
                lines.append("")

        # Connected resources
        if bubble_names:
            lines.append("---")
            lines.append("")
            lines.append("## Connected Resources")
            lines.append("")
            lines.append(f"### Bubbles ({len(bubble_names)})")
            for name in bubble_names:
                lines.append(f"- {name}")
            lines.append("")

        return "\n".join(lines)

    # =========================================================================
    # Bubble Export
    # =========================================================================

    def export_bubble_markdown(
        self,
        bubble,
        door_names: list[tuple[str, str | None]],  # (door_name, connected_bubble_name)
        poi_names: list[tuple[str, str | None]],  # (poi_name, poi_type)
        npc_names: list[str],
    ) -> str:
        """
        Export a Bubble to Markdown.

        Args:
            bubble: Bubble entity with fields
            door_names: List of (door_name, connected_bubble_name) tuples
            poi_names: List of (poi_name, poi_type) tuples
            npc_names: List of NPC names

        Returns:
            Markdown string
        """
        # Get bubble name
        name_content = self._get_field_content(bubble.fields, "bubble_name")
        bubble_name = extract_bubble_name(name_content) if name_content else f"Bubble {bubble.id[:8]}"

        lines = [f"# Bubble: {bubble_name}", ""]

        # Add fields by layer
        for layer_num in range(1, 8):
            layer_name = LAYER_NAMES.get(layer_num, f"Layer {layer_num}")
            layer_fields = get_bubble_fields_by_layer(layer_num)

            # Check if layer has any content
            has_content = any(
                self._get_field_content(bubble.fields, f["name"])
                for f in layer_fields
            )

            if has_content:
                lines.append(f"## Layer {layer_num}: {layer_name}")
                lines.append("")

                for schema in layer_fields:
                    content = self._get_field_content(bubble.fields, schema["name"])
                    if content:
                        lines.append(f"### {schema['label']}")
                        lines.append("")
                        lines.append(content)
                        lines.append("")

        # Connected resources
        has_resources = door_names or poi_names or npc_names
        if has_resources:
            lines.append("---")
            lines.append("")
            lines.append("## Connected Resources")
            lines.append("")

            if door_names:
                lines.append(f"### Doors ({len(door_names)})")
                for door_name, connected_name in door_names:
                    if connected_name:
                        lines.append(f"- {door_name} → {connected_name}")
                    else:
                        lines.append(f"- {door_name}")
                lines.append("")

            if poi_names:
                lines.append(f"### Points of Interest ({len(poi_names)})")
                for poi_name, poi_type in poi_names:
                    if poi_type:
                        lines.append(f"- {poi_name} ({poi_type})")
                    else:
                        lines.append(f"- {poi_name}")
                lines.append("")

            if npc_names:
                lines.append(f"### NPCs ({len(npc_names)})")
                for npc_name in npc_names:
                    lines.append(f"- {npc_name}")
                lines.append("")

        return "\n".join(lines)

    # =========================================================================
    # Door Export
    # =========================================================================

    def export_door_markdown(
        self,
        door,
        source_bubble_name: str,
        connected_bubble_name: str | None,
    ) -> str:
        """
        Export a Door to Markdown.

        Args:
            door: Door entity with fields
            source_bubble_name: Name of the source bubble
            connected_bubble_name: Name of connected bubble (if open)

        Returns:
            Markdown string
        """
        # Get door name
        name_content = self._get_field_content(door.fields, "door_name")
        door_name = extract_door_name(name_content) if name_content else f"Door {door.id[:8]}"

        lines = [f"# Door: {door_name}", ""]

        # Status indicator
        status_labels = {"open": "Open", "sealed": "Sealed", "unknown": "Unknown"}
        lines.append(f"**Status:** {status_labels.get(door.status, door.status)}")
        lines.append("")

        # Connection info
        lines.append("## Connection")
        lines.append("")
        if door.status == "open" and connected_bubble_name:
            lines.append(f"**{source_bubble_name}** ↔ **{connected_bubble_name}**")
        elif door.status == "sealed":
            lines.append(f"**{source_bubble_name}** ⛔ (Sealed)")
        else:
            lines.append(f"**{source_bubble_name}** → ???")
        lines.append("")

        # Identity fields
        lines.append("## Door Identity")
        lines.append("")
        for schema in DOOR_IDENTITY_FIELDS:
            content = self._get_field_content(door.fields, schema["name"])
            if content:
                lines.append(f"### {schema['label']}")
                lines.append("")
                lines.append(content)
                lines.append("")

        # Status-specific fields
        if door.status == "open":
            status_fields = DOOR_OPEN_FIELDS
            section_title = "Open Door Details"
        elif door.status == "sealed":
            status_fields = DOOR_SEALED_FIELDS
            section_title = "Sealed Door Details"
        else:
            status_fields = DOOR_UNKNOWN_FIELDS
            section_title = "Unknown Door Details"

        # Check if we have any status-specific content
        has_status_content = any(
            self._get_field_content(door.fields, f["name"])
            for f in status_fields
        )

        if has_status_content:
            lines.append(f"## {section_title}")
            lines.append("")
            for schema in status_fields:
                content = self._get_field_content(door.fields, schema["name"])
                if content:
                    lines.append(f"### {schema['label']}")
                    lines.append("")
                    lines.append(content)
                    lines.append("")

        # Connected resources
        lines.append("---")
        lines.append("")
        lines.append("## Connected Resources")
        lines.append("")
        lines.append("### Bubbles")
        lines.append(f"- Source: {source_bubble_name}")
        if connected_bubble_name:
            lines.append(f"- Connected: {connected_bubble_name}")
        lines.append("")

        return "\n".join(lines)

    # =========================================================================
    # POI Export
    # =========================================================================

    def export_poi_markdown(
        self,
        poi,
        bubble_name: str,
        npc_names: list[str],
    ) -> str:
        """
        Export a POI to Markdown.

        Args:
            poi: POI entity with fields
            bubble_name: Name of parent bubble
            npc_names: List of associated NPC names

        Returns:
            Markdown string
        """
        # Get POI name
        name_content = self._get_field_content(poi.fields, "poi_name")
        poi_name = name_content.split("\n")[0][:50] if name_content else f"POI {poi.id[:8]}"

        # Get POI type
        type_content = self._get_field_content(poi.fields, "poi_type")
        poi_type = type_content.split("\n")[0] if type_content else None

        lines = [f"# {poi_name}", ""]

        if poi_type:
            lines.append(f"**Type:** {poi_type}")
            lines.append("")

        lines.append(f"**Location:** {bubble_name}")
        lines.append("")

        # Add each field (skip name and type which we already used)
        for schema in POI_FIELDS:
            if schema["name"] in ("poi_name", "poi_type"):
                continue
            content = self._get_field_content(poi.fields, schema["name"])
            if content:
                lines.append(f"## {schema['label']}")
                lines.append("")
                lines.append(content)
                lines.append("")

        # Connected resources
        lines.append("---")
        lines.append("")
        lines.append("## Connected Resources")
        lines.append("")
        lines.append("### Parent Bubble")
        lines.append(f"- {bubble_name}")
        lines.append("")

        if npc_names:
            lines.append(f"### NPCs ({len(npc_names)})")
            for npc_name in npc_names:
                lines.append(f"- {npc_name}")
            lines.append("")

        return "\n".join(lines)

    # =========================================================================
    # NPC Export
    # =========================================================================

    def export_npc_markdown(
        self,
        npc,
        bubble_name: str,
        poi_name: str | None = None,
        faction_name: str | None = None,
    ) -> str:
        """
        Export an NPC to Markdown.

        Args:
            npc: NPC entity with fields
            bubble_name: Name of parent bubble
            poi_name: Name of associated POI (if any)
            faction_name: Name of associated faction (if any)

        Returns:
            Markdown string
        """
        # Get NPC name
        name_content = self._get_field_content(npc.fields, "npc_name")
        npc_name = name_content.split("\n")[0][:50] if name_content else f"NPC {npc.id[:8]}"

        lines = [f"# {npc_name}", ""]

        lines.append(f"**Location:** {bubble_name}")
        if poi_name:
            lines.append(f"**Found at:** {poi_name}")
        if faction_name:
            lines.append(f"**Faction:** {faction_name}")
        lines.append("")

        # Add each field (skip name which we already used)
        for schema in NPC_FIELDS:
            if schema["name"] == "npc_name":
                continue
            content = self._get_field_content(npc.fields, schema["name"])
            if content:
                lines.append(f"## {schema['label']}")
                lines.append("")
                lines.append(content)
                lines.append("")

        # Connected resources
        lines.append("---")
        lines.append("")
        lines.append("## Connected Resources")
        lines.append("")
        lines.append("### Associations")
        lines.append(f"- Bubble: {bubble_name}")
        if poi_name:
            lines.append(f"- POI: {poi_name}")
        if faction_name:
            lines.append(f"- Faction: {faction_name}")
        lines.append("")

        return "\n".join(lines)

    # =========================================================================
    # PDF Conversion
    # =========================================================================

    def markdown_to_pdf(self, markdown_content: str, title: str = "Export") -> bytes:
        """
        Convert Markdown to PDF.

        Args:
            markdown_content: Markdown string
            title: Document title for metadata

        Returns:
            PDF as bytes
        """
        # Convert markdown to HTML
        html_content = markdown.markdown(
            markdown_content,
            extensions=["tables", "fenced_code"],
        )

        # Wrap in full HTML document
        full_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
</head>
<body>
{html_content}
</body>
</html>
"""

        # Generate PDF
        pdf_buffer = io.BytesIO()
        HTML(string=full_html).write_pdf(
            pdf_buffer,
            stylesheets=[CSS(string=PDF_CSS)],
        )
        pdf_buffer.seek(0)

        return pdf_buffer.getvalue()
