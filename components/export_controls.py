"""
Export controls component for downloading Markdown and PDF exports.
"""

import streamlit as st

from services.export_service import ExportService


def export_section(
    entity_type: str,
    entity_name: str,
    markdown_content: str,
    key_prefix: str,
) -> None:
    """
    Render an export section with Markdown and PDF download buttons.

    Args:
        entity_type: Type of entity (for display purposes)
        entity_name: Name of the entity being exported
        markdown_content: Pre-generated Markdown content
        key_prefix: Unique prefix for widget keys
    """
    export_service = ExportService()

    with st.expander("📤 Export", expanded=False):
        st.caption(f"Download {entity_name} as Markdown or PDF")

        col1, col2 = st.columns(2)

        # Sanitize filename
        safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in entity_name)
        safe_name = safe_name[:50]  # Limit length

        with col1:
            st.download_button(
                label="📄 Download Markdown",
                data=markdown_content,
                file_name=f"{safe_name}.md",
                mime="text/markdown",
                key=f"{key_prefix}_download_md",
                use_container_width=True,
            )

        with col2:
            # Generate PDF on-demand
            try:
                pdf_bytes = export_service.markdown_to_pdf(markdown_content, entity_name)
                st.download_button(
                    label="📑 Download PDF",
                    data=pdf_bytes,
                    file_name=f"{safe_name}.pdf",
                    mime="application/pdf",
                    key=f"{key_prefix}_download_pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"PDF generation failed: {str(e)}")
                st.caption("Try downloading as Markdown instead.")
